#!/usr/bin/env python3
"""Evaluate the tencent_demo CA agent against the text2sql benchmark.

Reads questions from text2sql_benchmark_refined.md, submits each to the
Conversational Analytics agent, extracts the generated SQL and query results,
computes similarity scores, and writes a JSON results file consumed by the
report generator.
"""

import json
import os
import re
import subprocess
import sys
import time
import difflib
import sqlparse

from google.cloud import geminidataanalytics

BENCHMARK_FILE = os.path.join(os.path.dirname(__file__), "..", "text2sql_benchmark_refined.md")
OUTPUT_FILE = os.path.join(os.path.dirname(__file__), "eval_results.json")

BILLING_PROJECT = "lufeng-demo"
LOCATION = "global"
DATA_AGENT_ID = "agent_24cb3d6b-4eab-4b1c-9895-1a0b8fb9cd30"

REQUEST_TIMEOUT = 600
DELAY_BETWEEN_QUERIES = 5


# ---------------------------------------------------------------------------
# Benchmark parser
# ---------------------------------------------------------------------------

def parse_benchmark(filepath):
    """Parse the refined benchmark markdown into a list of question entries."""
    with open(filepath, "r") as f:
        content = f.read()

    sections = re.split(r"^## Q(\d+)\s*$", content, flags=re.MULTILINE)
    questions = []
    i = 1
    while i < len(sections):
        qnum = int(sections[i])
        body = sections[i + 1]

        q_match = re.search(
            r"\*\*Question:\*\*\s*(.*?)(?=\n\n|\n```)", body, re.DOTALL
        )
        question = q_match.group(1).strip() if q_match else ""

        sql_match = re.search(r"```sql\s*\n(.*?)```", body, re.DOTALL)
        sql = sql_match.group(1).strip() if sql_match else ""

        result_match = re.search(
            r"\*\*Result:\*\*\s*\n(.*?)(?=\n---|\Z)", body, re.DOTALL
        )
        result_md = result_match.group(1).strip() if result_match else ""

        questions.append({
            "num": qnum,
            "question": question,
            "benchmark_sql": sql,
            "benchmark_result": result_md,
        })
        i += 2

    return questions


def parse_md_table(md_text):
    """Parse a markdown table string into a list of dicts."""
    lines = [l.strip() for l in md_text.strip().splitlines() if l.strip()]
    if len(lines) < 3:
        return []
    header_line = lines[0]
    headers = [h.strip() for h in header_line.strip("|").split("|")]
    rows = []
    for line in lines[2:]:
        vals = [v.strip() for v in line.strip("|").split("|")]
        row = {}
        for h, v in zip(headers, vals):
            row[h] = v
        rows.append(row)
    return rows


# ---------------------------------------------------------------------------
# CA agent interaction
# ---------------------------------------------------------------------------

def query_agent(question_text):
    """Submit a question to the CA agent and return (sql, result_rows, final_text, error)."""
    data_chat_client = geminidataanalytics.DataChatServiceClient()

    messages = [geminidataanalytics.Message()]
    messages[0].user_message.text = question_text

    data_agent_context = geminidataanalytics.DataAgentContext()
    data_agent_context.data_agent = (
        f"projects/{BILLING_PROJECT}/locations/{LOCATION}/dataAgents/{DATA_AGENT_ID}"
    )

    request = geminidataanalytics.ChatRequest(
        parent=f"projects/{BILLING_PROJECT}/locations/{LOCATION}",
        messages=messages,
        data_agent_context=data_agent_context,
    )

    generated_sql = ""
    result_rows = []
    result_fields = []
    final_text_parts = []
    bq_job_id = ""

    try:
        stream = data_chat_client.chat(request=request, timeout=REQUEST_TIMEOUT)
        for response in stream:
            m = response.system_message

            if m.text:
                text_type = str(m.text.text_type) if hasattr(m.text, "text_type") else ""
                if "FINAL_RESPONSE" in text_type or m.text.text_type == 2:
                    for part in m.text.parts:
                        final_text_parts.append(part)

            if m.data:
                d = m.data
                if d.generated_sql:
                    generated_sql = d.generated_sql
                if d.big_query_job and d.big_query_job.job_id and not bq_job_id:
                    bq_job_id = d.big_query_job.job_id
                if d.result and d.result.data:
                    r = d.result
                    result_fields = [f.name for f in r.schema.fields]
                    for row in r.data:
                        row_dict = {}
                        for field in result_fields:
                            val = row.get(field)
                            if val is None:
                                row_dict[field] = None
                            elif isinstance(val, float):
                                if val == int(val) and abs(val) < 1e15:
                                    row_dict[field] = str(int(val))
                                else:
                                    row_dict[field] = str(val)
                            else:
                                row_dict[field] = str(val)
                        result_rows.append(row_dict)

    except Exception as e:
        return "", [], "\n".join(final_text_parts), str(e)

    if not generated_sql and bq_job_id:
        generated_sql = _get_sql_from_bq_job(bq_job_id)

    return generated_sql, result_rows, "\n".join(final_text_parts), ""


def _get_sql_from_bq_job(job_id):
    """Extract the SQL query from a BigQuery job."""
    try:
        result = subprocess.run(
            ["bq", "show", f"--project_id={BILLING_PROJECT}", "--format=json", "-j", job_id],
            capture_output=True, text=True, timeout=30,
        )
        if result.returncode == 0:
            job = json.loads(result.stdout)
            return job.get("configuration", {}).get("query", {}).get("query", "")
    except Exception:
        pass
    return ""


# ---------------------------------------------------------------------------
# SQL similarity scoring
# ---------------------------------------------------------------------------

def normalize_sql(sql):
    """Normalize SQL for comparison: lowercase, strip comments, normalize whitespace."""
    sql = sqlparse.format(
        sql,
        keyword_case="lower",
        identifier_case="lower",
        strip_comments=True,
        reindent=True,
        indent_width=2,
    )
    sql = re.sub(r"\s+", " ", sql).strip()
    sql = re.sub(r"`([^`]+)`", r"\1", sql)
    return sql


def sql_similarity(sql1, sql2):
    """Compute similarity between two SQL statements (0.0 – 1.0)."""
    if not sql1 or not sql2:
        return 0.0
    n1 = normalize_sql(sql1)
    n2 = normalize_sql(sql2)
    return difflib.SequenceMatcher(None, n1, n2).ratio()


def extract_sql_components(sql):
    """Extract key SQL structural components for comparison."""
    norm = normalize_sql(sql)
    components = {
        "tables": set(re.findall(r"(?:from|join)\s+([\w.]+)", norm)),
        "has_group_by": bool(re.search(r"group\s+by", norm)),
        "has_order_by": bool(re.search(r"order\s+by", norm)),
        "has_where": bool(re.search(r"\bwhere\b", norm)),
        "has_having": bool(re.search(r"\bhaving\b", norm)),
        "agg_functions": set(re.findall(r"(count|sum|avg|min|max)\s*\(", norm)),
        "has_window": bool(re.search(r"\bover\s*\(", norm)),
        "has_cte": bool(re.search(r"\bwith\b", norm)),
        "has_subquery": norm.count("select") > 1,
        "has_case": bool(re.search(r"\bcase\b", norm)),
    }
    return components


def structural_similarity(sql1, sql2):
    """Compare structural components of two SQL queries."""
    if not sql1 or not sql2:
        return 0.0, {}
    c1 = extract_sql_components(sql1)
    c2 = extract_sql_components(sql2)
    matches = 0
    total = 0
    details = {}
    for key in c1:
        total += 1
        if isinstance(c1[key], set):
            if c1[key] and c2[key]:
                overlap = len(c1[key] & c2[key]) / max(len(c1[key] | c2[key]), 1)
                matches += overlap
                details[key] = f"{overlap:.0%} overlap"
            elif not c1[key] and not c2[key]:
                matches += 1
                details[key] = "both empty"
            else:
                details[key] = f"mismatch: {c1[key]} vs {c2[key]}"
        else:
            if c1[key] == c2[key]:
                matches += 1
                details[key] = "match"
            else:
                details[key] = f"mismatch: {c1[key]} vs {c2[key]}"
    score = matches / total if total else 0.0
    return score, details


def compute_sql_score(benchmark_sql, agent_sql):
    """Compute SQL-only similarity scores."""
    text_sim = sql_similarity(benchmark_sql, agent_sql)
    struct_sim, struct_details = structural_similarity(benchmark_sql, agent_sql)
    return {
        "text_similarity": round(text_sim, 4),
        "structural_similarity": round(struct_sim, 4),
        "combined_score": 0.0,
        "structural_details": struct_details,
    }


def compute_combined_score(sql_score, result_comparison):
    """Compute combined score: 40% data match + 20% row match + 15% text + 15% struct + 10% col overlap."""
    text_sim = sql_score["text_similarity"]
    struct_sim = sql_score["structural_similarity"]

    b_rows = result_comparison.get("benchmark_row_count", 0)
    a_rows = result_comparison.get("agent_row_count", 0)
    if b_rows == 0 and a_rows == 0:
        row_score = 1.0
    elif b_rows == 0 or a_rows == 0:
        row_score = 0.0
    else:
        row_score = min(b_rows, a_rows) / max(b_rows, a_rows)

    col_overlap = result_comparison.get("column_overlap", 0.0)
    data_match = result_comparison.get("data_match_score", 0.0)

    combined = 0.4 * data_match + 0.2 * row_score + 0.15 * text_sim + 0.15 * struct_sim + 0.1 * col_overlap
    return round(combined, 4)


# ---------------------------------------------------------------------------
# Result comparison
# ---------------------------------------------------------------------------

def _fuzzy_col_match(b_cols, a_cols):
    """Count column matches: exact, or one name is a substring of the other."""
    b_unmatched = list(b_cols)
    a_unmatched = list(a_cols)
    matched = 0
    # Exact matches first
    for col in list(b_unmatched):
        if col in a_unmatched:
            b_unmatched.remove(col)
            a_unmatched.remove(col)
            matched += 1
    # Substring matches on remainder
    for bc in list(b_unmatched):
        for ac in list(a_unmatched):
            if bc in ac or ac in bc:
                b_unmatched.remove(bc)
                a_unmatched.remove(ac)
                matched += 1
                break
    return matched


def _fuzzy_col_mapping(b_cols, a_cols):
    """Build a mapping from benchmark column names to agent column names."""
    b_lower = [(c, c.lower()) for c in b_cols]
    a_lower = [(c, c.lower()) for c in a_cols]
    mapping = {}
    a_remaining = list(a_lower)
    # Exact matches first
    for bc, bl in b_lower:
        for ac, al in list(a_remaining):
            if bl == al:
                mapping[bc] = ac
                a_remaining.remove((ac, al))
                break
    # Substring matches on remainder
    for bc, bl in b_lower:
        if bc in mapping:
            continue
        for ac, al in list(a_remaining):
            if bl in al or al in bl:
                mapping[bc] = ac
                a_remaining.remove((ac, al))
                break
    return mapping


_MONTH_ABBR = {
    "jan": "01", "feb": "02", "mar": "03", "apr": "04", "may": "05", "jun": "06",
    "jul": "07", "aug": "08", "sep": "09", "oct": "10", "nov": "11", "dec": "12",
}


def _normalize_date_str(s):
    """Try to normalize date-like strings to YYYY-MM or YYYY-MM-DD."""
    import re
    m = re.match(r"^(\d{4})-(\d{2})(?:-\d{2})?$", s)
    if m:
        return f"{m.group(1)}-{m.group(2)}"
    m = re.match(r"^([A-Za-z]{3})-(\d{2})$", s)
    if m:
        mon = _MONTH_ABBR.get(m.group(1).lower())
        if mon:
            return f"20{m.group(2)}-{mon}"
    return None


def _values_match(v1, v2):
    """Fuzzy value comparison: '0' == '0.0', '53.113' ≈ '53.114', 'Jan-24' == '2024-01'."""
    null_vals = {None, "NULL", "null", "None", ""}
    zero_vals = {"0", "0.0", "0.00"}

    def _is_null(v):
        if v in null_vals:
            return True
        return isinstance(v, str) and v.strip().upper() in ("NULL", "NONE", "")

    def _is_zero(v):
        if _is_null(v):
            return False
        try:
            return float(str(v).strip()) == 0
        except (ValueError, TypeError):
            return False

    if _is_null(v1) and _is_null(v2):
        return True
    if (_is_null(v1) and _is_zero(v2)) or (_is_zero(v1) and _is_null(v2)):
        return True
    if _is_null(v1) or _is_null(v2):
        return False
    s1 = str(v1).strip()
    s2 = str(v2).strip()
    if s1 == s2:
        return True
    d1 = _normalize_date_str(s1)
    d2 = _normalize_date_str(s2)
    if d1 and d2 and d1 == d2:
        return True
    try:
        f1 = float(s1)
        f2 = float(s2)
        if f1 == 0 and f2 == 0:
            return True
        if max(abs(f1), abs(f2)) == 0:
            return abs(f1 - f2) < 1e-6
        return abs(f1 - f2) / max(abs(f1), abs(f2)) < 0.001
    except (ValueError, TypeError):
        return s1.lower() == s2.lower()


def _build_row_key(row, key_cols):
    """Build a hashable key from the key columns of a row."""
    return tuple(str(row.get(c, "")).strip().lower() for c in key_cols)


def _detect_key_columns(rows, col_names):
    """Detect columns that look like keys (dates, labels, categories) vs numeric values."""
    if not rows or not col_names:
        return []
    null_strs = {"NULL", "null", "None", "NONE", ""}
    key_cols = []
    for col in col_names:
        vals = []
        for i in range(min(len(rows), 20)):
            v = rows[i].get(col)
            if v is None:
                continue
            s = str(v).strip()
            if s.upper() in null_strs:
                continue
            vals.append(s)
        if not vals:
            continue
        numeric_count = 0
        for v in vals:
            try:
                float(v)
                numeric_count += 1
            except (ValueError, TypeError):
                pass
        if numeric_count / max(len(vals), 1) < 0.5:
            key_cols.append(col)
    return key_cols


def _data_match_score(benchmark_rows, agent_rows, col_mapping):
    """Compare cell values across matched rows and columns. Returns 0.0–1.0.

    Uses key-based row alignment when possible (matching on date/label columns),
    falls back to positional matching otherwise.
    """
    if not benchmark_rows or not agent_rows or not col_mapping:
        return 0.0

    b_key_cols = _detect_key_columns(benchmark_rows, list(col_mapping.keys()))
    a_key_cols = [col_mapping[k] for k in b_key_cols if k in col_mapping]

    use_key_match = len(b_key_cols) > 0 and len(b_key_cols) == len(a_key_cols)

    if use_key_match:
        a_index = {}
        for a_row in agent_rows:
            key = _build_row_key(a_row, a_key_cols)
            a_index[key] = a_row

        total_cells = 0
        matched_cells = 0
        value_cols = {b: a for b, a in col_mapping.items() if b not in b_key_cols}
        if not value_cols:
            value_cols = col_mapping

        for b_row in benchmark_rows:
            b_key = _build_row_key(b_row, b_key_cols)
            a_row = a_index.get(b_key)
            if a_row is None:
                total_cells += len(value_cols)
                continue
            for b_col, a_col in value_cols.items():
                total_cells += 1
                if _values_match(b_row.get(b_col), a_row.get(a_col)):
                    matched_cells += 1
        if total_cells == 0:
            return 0.0
        return matched_cells / total_cells
    else:
        compare_rows = min(len(benchmark_rows), len(agent_rows))
        total_cells = 0
        matched_cells = 0
        for i in range(compare_rows):
            b_row = benchmark_rows[i]
            a_row = agent_rows[i]
            for b_col, a_col in col_mapping.items():
                total_cells += 1
                if _values_match(b_row.get(b_col), a_row.get(a_col)):
                    matched_cells += 1
        if total_cells == 0:
            return 0.0
        return matched_cells / total_cells


def compare_results(benchmark_md, agent_rows):
    """Compare benchmark markdown table results with agent results."""
    benchmark_rows = parse_md_table(benchmark_md)

    if not benchmark_rows and not agent_rows:
        return {"match": True, "data_match_score": 1.0, "summary": "Both returned empty results"}
    if not benchmark_rows:
        return {"match": False, "data_match_score": 0.0, "summary": "Benchmark has no results, agent returned data"}
    if not agent_rows:
        return {"match": False, "data_match_score": 0.0, "summary": "Agent returned no results, benchmark has data"}

    b_count = len(benchmark_rows)
    a_count = len(agent_rows)

    b_cols = set(benchmark_rows[0].keys()) if benchmark_rows else set()
    a_cols = set(agent_rows[0].keys()) if agent_rows else set()
    b_cols_lower = [c.lower() for c in b_cols]
    a_cols_lower = [c.lower() for c in a_cols]
    matched = _fuzzy_col_match(b_cols_lower, a_cols_lower)
    total_unique = max(len(b_cols_lower), len(a_cols_lower))
    col_overlap = matched / max(total_unique, 1)

    col_mapping = _fuzzy_col_mapping(list(b_cols), list(a_cols))
    data_score = _data_match_score(benchmark_rows, agent_rows, col_mapping)

    summary_parts = [
        f"Benchmark: {b_count} rows, {len(b_cols)} cols",
        f"Agent: {a_count} rows, {len(a_cols)} cols",
        f"Column overlap: {col_overlap:.0%}",
        f"Data match: {data_score:.0%}",
    ]

    return {
        "match": (b_count == a_count and data_score == 1.0) or (b_count == a_count and col_overlap > 0.5),
        "benchmark_row_count": b_count,
        "agent_row_count": a_count,
        "benchmark_columns": sorted(b_cols),
        "agent_columns": sorted(a_cols),
        "column_overlap": round(col_overlap, 4),
        "data_match_score": round(data_score, 4),
        "summary": "; ".join(summary_parts),
    }


def agent_rows_to_md(rows):
    """Convert list-of-dicts to a markdown table string."""
    if not rows:
        return "(empty result set)"
    headers = list(rows[0].keys())
    col_w = {h: len(h) for h in headers}
    for r in rows:
        for h in headers:
            col_w[h] = max(col_w[h], len(str(r.get(h, ""))))
    hdr = "| " + " | ".join(h.ljust(col_w[h]) for h in headers) + " |"
    sep = "| " + " | ".join("-" * col_w[h] for h in headers) + " |"
    data = []
    for r in rows:
        data.append(
            "| " + " | ".join(str(r.get(h, "")).ljust(col_w[h]) for h in headers) + " |"
        )
    return "\n".join([hdr, sep] + data)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Run Text2SQL evaluation")
    parser.add_argument("--questions", type=str, default=None,
                        help="Comma-separated question numbers to run, e.g. '5,18,23'. "
                             "If omitted, runs all questions.")
    args = parser.parse_args()

    only_nums = None
    if args.questions:
        only_nums = set(int(x.strip()) for x in args.questions.split(","))

    benchmark_path = os.path.abspath(BENCHMARK_FILE)
    print(f"Parsing benchmark: {benchmark_path}")
    questions = parse_benchmark(benchmark_path)
    print(f"Found {len(questions)} questions.\n")

    if only_nums:
        questions = [q for q in questions if q["num"] in only_nums]
        print(f"Running subset: {sorted(only_nums)} ({len(questions)} questions)\n")

    # Load existing results so we can merge partial reruns
    output_path = os.path.abspath(OUTPUT_FILE)
    existing_results = {}
    if only_nums and os.path.exists(output_path):
        with open(output_path) as f:
            for r in json.load(f):
                existing_results[r["num"]] = r

    results = []
    for q in questions:
        num = q["num"]
        print(f"{'='*60}")
        print(f"Q{num:02d}: {q['question'][:100]}...")
        print(f"{'='*60}")

        t0 = time.time()
        agent_sql, agent_rows, agent_text, error = query_agent(q["question"])
        elapsed = time.time() - t0

        if error:
            print(f"  ERROR: {error[:200]}")
        else:
            print(f"  Agent SQL: {agent_sql[:120]}..." if len(agent_sql) > 120 else f"  Agent SQL: {agent_sql}")
            print(f"  Agent rows: {len(agent_rows)}")

        sql_score = compute_sql_score(q["benchmark_sql"], agent_sql)
        result_comparison = compare_results(q["benchmark_result"], agent_rows)
        sql_score["combined_score"] = compute_combined_score(sql_score, result_comparison)

        print(f"  SQL score: {sql_score['combined_score']:.2f} "
              f"(text={sql_score['text_similarity']:.2f}, "
              f"struct={sql_score['structural_similarity']:.2f})")
        print(f"  Result: {result_comparison['summary']}")
        print(f"  Time: {elapsed:.1f}s\n")

        results.append({
            "num": num,
            "question": q["question"],
            "benchmark_sql": q["benchmark_sql"],
            "benchmark_result": q["benchmark_result"],
            "agent_sql": agent_sql,
            "agent_result_rows": agent_rows,
            "agent_result_md": agent_rows_to_md(agent_rows),
            "agent_text": agent_text,
            "error": error,
            "sql_score": sql_score,
            "result_comparison": result_comparison,
            "elapsed_seconds": round(elapsed, 2),
        })

        if num < questions[-1]["num"]:
            time.sleep(DELAY_BETWEEN_QUERIES)

    # Merge new results into existing when running a subset
    if existing_results:
        for r in results:
            existing_results[r["num"]] = r
        final_results = [existing_results[k] for k in sorted(existing_results)]
    else:
        final_results = results

    with open(output_path, "w") as f:
        json.dump(final_results, f, indent=2, ensure_ascii=False)
    print(f"\nResults written to {output_path}")

    passed = sum(1 for r in final_results if r["sql_score"]["combined_score"] >= 0.3)
    total = len(final_results)
    avg_score = sum(r["sql_score"]["combined_score"] for r in final_results) / total if total else 0
    print(f"\nSummary: {passed}/{total} scored >= 0.3, avg combined score = {avg_score:.3f}")


if __name__ == "__main__":
    main()
