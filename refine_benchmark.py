#!/usr/bin/env python3
"""Parse benchmark file, replace table names, run queries, and build output."""

import re
import subprocess
import sys
import os

SOURCE = "source/thoth_text2sql_benchmark.md"
OUTPUT = "text2sql_benchmark_refined.md"

TABLE_MAP = {
    "`loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`": "`lufeng-demo.tencent_game.dl2_ps_plus_players`",
    "`techland-tencent.dl2.dwm_dl2_full_register_and_active_d_nologinchannel`": "`lufeng-demo.tencent_game.dwm_dl2_full_register_and_active_d_nologinchannel`",
    "`techland-tencent.dl2.dwd_dl2_player_active_d`": "`lufeng-demo.tencent_game.dwd_dl2_player_active_d`",
    "`loyal-polymer-136423.telemetry_dl2_prod.quests`": "`lufeng-demo.tencent_game.quests`",
    "`techland-tencent.dl2.dim_quest_objective_info`": "`lufeng-demo.tencent_game.dim_quest_objective_info`",
    "`loyal-polymer-136423.telemetry_dl2_prod.session_created`": "`lufeng-demo.tencent_game.session_created`",
    "`techland-tencent.analytics_prod.ods_dl2_igc_d`": "`lufeng-demo.tencent_game.ods_dl2_igc_d`",
}

def parse_benchmark(filepath):
    with open(filepath, "r") as f:
        content = f.read()

    sections = re.split(r'^## #(\d+)\s*$', content, flags=re.MULTILINE)
    questions = []
    i = 1
    while i < len(sections):
        qnum = int(sections[i])
        body = sections[i + 1]

        q_match = re.search(r'### question_standard\s*\n\s*(.*?)(?=\n\n|\n###|\n\*\*)', body, re.DOTALL)
        question = q_match.group(1).strip() if q_match else ""

        sql_match = re.search(r'### sql_standard\s*\n\s*```sql\s*\n(.*?)```', body, re.DOTALL)
        sql = sql_match.group(1).strip() if sql_match else ""

        questions.append({"num": qnum, "question": question, "sql": sql})
        i += 2

    return questions


DATE_FIXES = {
    1: [
        ("DATE '2024-12-01' AS end_date", "DATE '2024-12-09' AS end_date"),
    ],
    2: [
        ("DATE '2026-01-24' AS end_date", "DATE '2025-11-20' AS end_date"),
        ("t.register_date BETWEEN 20240101 AND 20260124",
         "t.register_date BETWEEN 20240101 AND 20251120"),
    ],
    22: [
        ("DATE '2024-12-18' AS end_date", "DATE '2024-12-31' AS end_date"),
    ],
}


def replace_tables(sql):
    for old, new in TABLE_MAP.items():
        sql = sql.replace(old, new)
    return sql


def fix_dates(sql, qnum):
    for old, new in DATE_FIXES.get(qnum, []):
        sql = sql.replace(old, new)
    return sql


def run_query(sql, max_rows=10000):
    cmd = [
        "bq", "query",
        "--project_id=lufeng-demo",
        "--use_legacy_sql=false",
        f"--max_rows={max_rows}",
        "--format=prettyjson",
        sql
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        if result.returncode != 0:
            return f"ERROR: {result.stderr.strip()}"
        return result.stdout.strip()
    except subprocess.TimeoutExpired:
        return "ERROR: Query timed out after 180 seconds"


def json_to_table(json_str):
    """Convert bq prettyjson output to a markdown table."""
    import json
    try:
        rows = json.loads(json_str)
    except (json.JSONDecodeError, ValueError):
        return json_str

    if not rows:
        return "(empty result set)"

    headers = list(rows[0].keys())
    col_widths = {h: len(h) for h in headers}
    str_rows = []
    for row in rows:
        str_row = {}
        for h in headers:
            val = row.get(h)
            if val is None:
                s = "NULL"
            elif isinstance(val, float):
                if val == int(val) and abs(val) < 1e15:
                    s = str(int(val))
                else:
                    s = f"{val:.4f}" if abs(val) < 100 else f"{val:.2f}"
            else:
                s = str(val)
            str_row[h] = s
            col_widths[h] = max(col_widths[h], len(s))
        str_rows.append(str_row)

    header_line = "| " + " | ".join(h.ljust(col_widths[h]) for h in headers) + " |"
    sep_line = "| " + " | ".join("-" * col_widths[h] for h in headers) + " |"
    data_lines = []
    for sr in str_rows:
        data_lines.append("| " + " | ".join(sr[h].ljust(col_widths[h]) for h in headers) + " |")

    return "\n".join([header_line, sep_line] + data_lines)


def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    print(f"Parsing {SOURCE}...")
    questions = parse_benchmark(SOURCE)
    print(f"Found {len(questions)} questions.")

    out_parts = ["# DL2 Text2SQL Benchmark (Refined)\n"]
    out_parts.append("Validated against `lufeng-demo.tencent_game` BigQuery tables with mock data.\n")
    out_parts.append("---\n")

    for q in questions:
        num = q["num"]
        question = q["question"]
        sql = replace_tables(q["sql"])
        sql = fix_dates(sql, num)

        print(f"\n--- Q{num}: Running query...")
        result_json = run_query(sql)

        if result_json.startswith("ERROR"):
            result_md = f"**{result_json}**"
            print(f"  Q{num}: {result_json[:120]}")
        else:
            result_md = json_to_table(result_json)
            line_count = result_md.count("\n") + 1
            print(f"  Q{num}: OK ({line_count} lines)")

        out_parts.append(f"## Q{num:02d}\n")
        out_parts.append(f"**Question:** {question}\n")
        out_parts.append(f"```sql\n{sql}\n```\n")
        out_parts.append(f"**Result:**\n")
        out_parts.append(f"{result_md}\n")
        out_parts.append("---\n")

    with open(OUTPUT, "w") as f:
        f.write("\n".join(out_parts))

    print(f"\nDone! Output written to {OUTPUT}")


if __name__ == "__main__":
    main()
