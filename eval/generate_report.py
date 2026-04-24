#!/usr/bin/env python3
"""Generate an HTML evaluation report from eval_results.json."""

import json
import html
import os
import sys
from datetime import datetime, timezone

RESULTS_FILE = os.path.join(os.path.dirname(__file__), "eval_results.json")
OUTPUT_FILE = os.path.join(os.path.dirname(__file__), "report.html")


def score_color(score):
    if score >= 0.7:
        return "#22c55e"
    if score >= 0.4:
        return "#eab308"
    return "#ef4444"


def score_label(score):
    if score >= 0.7:
        return "High"
    if score >= 0.4:
        return "Medium"
    return "Low"


def escape(text):
    return html.escape(str(text)) if text else ""


def build_html(results):
    total = len(results)
    avg_combined = sum(r["sql_score"]["combined_score"] for r in results) / total if total else 0
    avg_text = sum(r["sql_score"]["text_similarity"] for r in results) / total if total else 0
    avg_struct = sum(r["sql_score"]["structural_similarity"] for r in results) / total if total else 0
    high = sum(1 for r in results if r["sql_score"]["combined_score"] >= 0.7)
    medium = sum(1 for r in results if 0.4 <= r["sql_score"]["combined_score"] < 0.7)
    low = sum(1 for r in results if r["sql_score"]["combined_score"] < 0.4)
    errors = sum(1 for r in results if r.get("error"))
    total_time = sum(r.get("elapsed_seconds", 0) for r in results)
    avg_time = total_time / total if total else 0

    avg_data_match = sum(r["result_comparison"].get("data_match_score", 0) for r in results) / total if total else 0
    result_match = sum(1 for r in results if r["result_comparison"].get("match"))
    row_match_count = sum(
        1 for r in results
        if r["result_comparison"].get("benchmark_row_count", -1)
        == r["result_comparison"].get("agent_row_count", -2)
    )
    avg_col_overlap = sum(r["result_comparison"].get("column_overlap", 0) for r in results) / total if total else 0

    def _row_score(r):
        b = r["result_comparison"].get("benchmark_row_count", 0)
        a = r["result_comparison"].get("agent_row_count", 0)
        if b == 0 and a == 0:
            return 1.0
        if b == 0 or a == 0:
            return 0.0
        return min(b, a) / max(b, a)

    avg_row_score = sum(_row_score(r) for r in results) / total if total else 0

    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    rows_html = []
    detail_sections = []

    for r in results:
        num = r["num"]
        sc = r["sql_score"]["combined_score"]
        color = score_color(sc)
        label = score_label(sc)
        err_badge = f'<span class="badge badge-error" data-i18n="error">ERROR</span>' if r.get("error") else ""

        rc = r["result_comparison"]
        b_rows = rc.get("benchmark_row_count", 0)
        a_rows = rc.get("agent_row_count", 0)
        row_sc = _row_score(r)
        row_color = score_color(row_sc)
        col_ov = rc.get("column_overlap", 0)
        col_color = score_color(col_ov)
        data_match = rc.get("data_match_score", 0)

        rows_html.append(f"""
        <tr onclick="document.getElementById('detail-{num}').scrollIntoView({{behavior:'smooth'}})" style="cursor:pointer">
          <td>Q{num:02d}</td>
          <td class="q-text">{escape(r['question'][:90])}{'...' if len(r['question'])>90 else ''}</td>
          <td><span class="score-pill" style="background:{color}">{sc:.2f} (<span data-i18n="score_{label.lower()}">{label}</span>)</span></td>
          <td style="color:{score_color(data_match)}">{data_match:.0%}</td>
          <td style="color:{row_color}">{row_sc:.2f} <span style="color:var(--muted);font-size:0.75rem">({b_rows}/{a_rows})</span></td>
          <td>{r['sql_score']['text_similarity']:.2f}</td>
          <td>{r['sql_score']['structural_similarity']:.2f}</td>
          <td style="color:{col_color}">{col_ov:.0%}</td>
          <td>{r.get('elapsed_seconds', 0):.1f}s</td>
          <td>{err_badge}</td>
        </tr>""")

        struct_details_html = ""
        sd = r["sql_score"].get("structural_details", {})
        if sd:
            sd_rows = "".join(
                f"<tr><td>{escape(k)}</td><td>{escape(v)}</td></tr>" for k, v in sd.items()
            )
            struct_details_html = f"""
            <details><summary data-i18n="struct_details">Structural Details</summary>
            <table class="struct-table"><tr><th data-i18n="component">Component</th><th data-i18n="status">Status</th></tr>{sd_rows}</table>
            </details>"""

        d_data = rc.get("data_match_score", 0)
        d_row = _row_score(r)
        d_text = r['sql_score']['text_similarity']
        d_struct = r['sql_score']['structural_similarity']
        d_col = rc.get("column_overlap", 0)

        no_sql_text = '(no SQL generated)'
        no_result_text = '(no result)'

        detail_sections.append(f"""
        <div class="detail-card" id="detail-{num}">
          <h3>Q{num:02d} — <span style="color:{color}">{sc:.2f}</span>
            <span style="font-size:0.8rem;font-weight:400;color:var(--muted)">
              &nbsp; Data:{d_data:.0%} &middot; Row:{d_row:.2f} &middot; Text:{d_text:.2f} &middot; Struct:{d_struct:.2f} &middot; Col:{d_col:.0%}
            </span>
          </h3>
          <div class="question-box">{escape(r['question'])}</div>

          <div class="sql-compare">
            <div class="sql-col">
              <h4 data-i18n="benchmark_sql">Benchmark SQL</h4>
              <pre><code>{escape(r['benchmark_sql'])}</code></pre>
            </div>
            <div class="sql-col">
              <h4 data-i18n="agent_sql">Agent SQL</h4>
              <pre><code>{escape(r['agent_sql']) if r['agent_sql'] else f'<span data-i18n="no_sql">{no_sql_text}</span>'}</code></pre>
            </div>
          </div>

          {struct_details_html}

          <div class="sql-compare">
            <div class="sql-col">
              <h4><span data-i18n="benchmark_result">Benchmark Result</span> ({r['result_comparison'].get('benchmark_row_count', 'N/A')} <span data-i18n="rows">rows</span>)</h4>
              <div class="result-box"><pre>{escape(r['benchmark_result'][:3000])}</pre></div>
            </div>
            <div class="sql-col">
              <h4><span data-i18n="agent_result">Agent Result</span> ({r['result_comparison'].get('agent_row_count', 'N/A')} <span data-i18n="rows">rows</span>)</h4>
              <div class="result-box"><pre>{escape(r['agent_result_md'][:3000]) if r['agent_result_md'] else f'<span data-i18n="no_result">{no_result_text}</span>'}</pre></div>
            </div>
          </div>

          <div class="result-summary">
            <strong data-i18n="result_comparison">Result Comparison:</strong> {escape(r['result_comparison'].get('summary', ''))}
          </div>
          {'<div class="error-box"><strong data-i18n="error_label">Error:</strong> ' + escape(r['error']) + '</div>' if r.get('error') else ''}
          {f'<div class="analysis-box"><strong data-i18n="root_cause">Root Cause Analysis:</strong> {escape(r["analysis"])}</div>' if r.get('analysis') else ''}
        </div>""")

    score_dist_data = json.dumps([r["sql_score"]["combined_score"] for r in results])

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>DL2 Text2SQL Agent Evaluation Report</title>
<style>
  :root {{ --bg: #0f172a; --card: #1e293b; --border: #334155; --text: #e2e8f0; --muted: #94a3b8; --accent: #3b82f6; }}
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{ background: var(--bg); color: var(--text); font-family: 'Inter', -apple-system, system-ui, sans-serif; line-height: 1.6; padding: 2rem; }}
  .container {{ max-width: 1400px; margin: 0 auto; }}
  h1 {{ font-size: 1.8rem; margin-bottom: 0.5rem; }}
  h2 {{ font-size: 1.3rem; margin: 2rem 0 1rem; color: var(--accent); }}
  h3 {{ font-size: 1.1rem; margin-bottom: 0.5rem; }}
  h4 {{ font-size: 0.9rem; margin-bottom: 0.3rem; color: var(--muted); }}
  .subtitle {{ color: var(--muted); margin-bottom: 2rem; }}

  .header-row {{ display: flex; align-items: center; justify-content: space-between; margin-bottom: 0.5rem; }}
  .lang-toggle {{ display: flex; background: var(--card); border: 1px solid var(--border); border-radius: 6px; overflow: hidden; }}
  .lang-btn {{ padding: 0.4rem 1rem; cursor: pointer; font-size: 0.85rem; border: none; background: transparent; color: var(--muted); transition: all 0.2s; }}
  .lang-btn.active {{ background: var(--accent); color: #fff; }}
  .lang-btn:hover:not(.active) {{ background: var(--border); color: var(--text); }}

  .stats-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 1rem; margin-bottom: 2rem; }}
  .stat-card {{ background: var(--card); border: 1px solid var(--border); border-radius: 8px; padding: 1.2rem; text-align: center; }}
  .stat-value {{ font-size: 2rem; font-weight: 700; }}
  .stat-label {{ font-size: 0.8rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.05em; }}

  table {{ width: 100%; border-collapse: collapse; background: var(--card); border-radius: 8px; overflow: hidden; margin-bottom: 2rem; }}
  th {{ background: #0f172a; padding: 0.75rem 1rem; text-align: left; font-size: 0.8rem; text-transform: uppercase; color: var(--muted); letter-spacing: 0.05em; position: sticky; top: 0; }}
  td {{ padding: 0.6rem 1rem; border-top: 1px solid var(--border); font-size: 0.85rem; }}
  tr:hover {{ background: rgba(59,130,246,0.08); }}
  .q-text {{ max-width: 300px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}

  .score-pill {{ display: inline-block; padding: 0.15rem 0.6rem; border-radius: 12px; color: #fff; font-weight: 600; font-size: 0.8rem; }}
  .badge {{ display: inline-block; padding: 0.1rem 0.5rem; border-radius: 4px; font-size: 0.75rem; font-weight: 600; }}
  .badge-ok {{ background: #166534; color: #bbf7d0; }}
  .badge-warn {{ background: #854d0e; color: #fef08a; }}
  .badge-error {{ background: #991b1b; color: #fecaca; }}

  .detail-card {{ background: var(--card); border: 1px solid var(--border); border-radius: 8px; padding: 1.5rem; margin-bottom: 1.5rem; }}
  .question-box {{ background: var(--bg); border-radius: 6px; padding: 1rem; margin-bottom: 1rem; font-style: italic; }}

  .sql-compare {{ display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; margin-bottom: 1rem; }}
  .sql-col pre {{ background: var(--bg); border-radius: 6px; padding: 0.8rem; overflow-x: auto; font-size: 0.78rem; max-height: 400px; overflow-y: auto; white-space: pre-wrap; word-break: break-word; }}
  .result-box {{ max-height: 300px; overflow: auto; }}
  .result-box pre {{ background: var(--bg); border-radius: 6px; padding: 0.8rem; font-size: 0.75rem; white-space: pre-wrap; word-break: break-all; }}
  .result-summary {{ padding: 0.5rem 0; color: var(--muted); font-size: 0.85rem; }}
  .error-box {{ background: #450a0a; border: 1px solid #991b1b; border-radius: 6px; padding: 0.8rem; margin-top: 0.5rem; font-size: 0.85rem; }}
  .analysis-box {{ background: #172554; border: 1px solid #1e40af; border-radius: 6px; padding: 0.8rem; margin-top: 0.5rem; font-size: 0.85rem; white-space: pre-wrap; }}
  .agent-text {{ background: var(--bg); border-radius: 6px; padding: 0.8rem; margin-top: 0.5rem; font-size: 0.85rem; color: var(--muted); }}
  .formula-box {{ background: var(--card); border: 1px solid var(--accent); border-radius: 8px; padding: 1rem; margin-bottom: 1.5rem; font-size: 0.9rem; text-align: center; }}

  .struct-table {{ font-size: 0.8rem; margin: 0.5rem 0; }}
  .struct-table th, .struct-table td {{ padding: 0.3rem 0.6rem; }}
  details {{ margin-bottom: 0.5rem; }}
  summary {{ cursor: pointer; color: var(--accent); font-size: 0.85rem; }}

  .chart-bar {{ display: flex; align-items: end; gap: 4px; height: 120px; margin-top: 0.5rem; }}
  .bar {{ flex: 1; border-radius: 3px 3px 0 0; min-width: 8px; position: relative; transition: height 0.3s; }}
  .bar:hover::after {{ content: attr(data-label); position: absolute; bottom: 100%; left: 50%; transform: translateX(-50%); background: var(--card); border: 1px solid var(--border); padding: 2px 6px; border-radius: 4px; font-size: 0.7rem; white-space: nowrap; }}

  @media (max-width: 900px) {{
    .sql-compare {{ grid-template-columns: 1fr; }}
    .stats-grid {{ grid-template-columns: repeat(2, 1fr); }}
  }}
</style>
</head>
<body>
<div class="container">
  <div class="header-row">
    <h1 data-i18n="title">DL2 Text2SQL Agent Evaluation Report</h1>
    <div class="lang-toggle">
      <button class="lang-btn active" onclick="setLang('en')">EN</button>
      <button class="lang-btn" onclick="setLang('zh')">中文</button>
    </div>
  </div>
  <p class="subtitle" data-i18n="subtitle">Agent: tencent_demo &mdash; Generated {now}</p>

  <div class="formula-box" data-i18n="formula">
    <strong>Combined Score</strong> = 0.4 &times; Data Match + 0.2 &times; Row Match + 0.15 &times; Text Sim + 0.15 &times; Struct Sim + 0.1 &times; Col Overlap
  </div>

  <div class="stats-grid">
    <div class="stat-card">
      <div class="stat-value">{total}</div>
      <div class="stat-label" data-i18n="stat_total">Total Questions</div>
    </div>
    <div class="stat-card">
      <div class="stat-value" style="color:{score_color(avg_combined)}">{avg_combined:.2f}</div>
      <div class="stat-label" data-i18n="stat_avg_combined">Avg Combined Score</div>
    </div>
    <div class="stat-card">
      <div class="stat-value" style="color:{score_color(avg_data_match)}">{avg_data_match:.0%}</div>
      <div class="stat-label" data-i18n="stat_avg_data">Avg Data Match (40%)</div>
    </div>
    <div class="stat-card">
      <div class="stat-value" style="color:{score_color(avg_row_score)}">{avg_row_score:.2f}</div>
      <div class="stat-label" data-i18n="stat_avg_row">Avg Row Match (20%)</div>
    </div>
    <div class="stat-card">
      <div class="stat-value">{avg_text:.2f}</div>
      <div class="stat-label" data-i18n="stat_avg_text">Avg Text Sim (15%)</div>
    </div>
    <div class="stat-card">
      <div class="stat-value">{avg_struct:.2f}</div>
      <div class="stat-label" data-i18n="stat_avg_struct">Avg Struct Sim (15%)</div>
    </div>
    <div class="stat-card">
      <div class="stat-value" style="color:{score_color(avg_col_overlap)}">{avg_col_overlap:.0%}</div>
      <div class="stat-label" data-i18n="stat_avg_col">Avg Col Overlap (10%)</div>
    </div>
    <div class="stat-card">
      <div class="stat-value" style="color:#22c55e">{high}</div>
      <div class="stat-label" data-i18n="stat_high">High (&ge;0.7)</div>
    </div>
    <div class="stat-card">
      <div class="stat-value" style="color:#eab308">{medium}</div>
      <div class="stat-label" data-i18n="stat_medium">Medium (0.4–0.7)</div>
    </div>
    <div class="stat-card">
      <div class="stat-value" style="color:#ef4444">{low}</div>
      <div class="stat-label" data-i18n="stat_low">Low (&lt;0.4)</div>
    </div>
    <div class="stat-card">
      <div class="stat-value">{errors}</div>
      <div class="stat-label" data-i18n="stat_errors">Errors</div>
    </div>
    <div class="stat-card">
      <div class="stat-value">{avg_time:.1f}s</div>
      <div class="stat-label" data-i18n="stat_avg_time">Avg Response Time</div>
    </div>
  </div>

  <h2 data-i18n="section_distribution">Score Distribution</h2>
  <div class="chart-bar" id="score-chart"></div>

  <h2 data-i18n="section_summary">Summary Table</h2>
  <table>
    <thead>
      <tr>
        <th>#</th>
        <th data-i18n="th_question">Question</th>
        <th data-i18n="th_combined">Combined</th>
        <th data-i18n="th_data">Data (40%)</th>
        <th data-i18n="th_row">Row (20%)</th>
        <th data-i18n="th_text">Text (15%)</th>
        <th data-i18n="th_struct">Struct (15%)</th>
        <th data-i18n="th_col">Col (10%)</th>
        <th data-i18n="th_time">Time</th>
        <th data-i18n="th_status">Status</th>
      </tr>
    </thead>
    <tbody>
      {''.join(rows_html)}
    </tbody>
  </table>

  <h2 data-i18n="section_details">Detailed Results</h2>
  {''.join(detail_sections)}

  <footer style="text-align:center;color:var(--muted);padding:2rem 0;font-size:0.8rem;">
    <span data-i18n="footer">DL2 Text2SQL Benchmark Evaluation &mdash; {total} questions &mdash; {now}</span>
  </footer>
</div>

<script>
const scores = {score_dist_data};
const chart = document.getElementById('score-chart');
scores.forEach((s, i) => {{
  const bar = document.createElement('div');
  bar.className = 'bar';
  bar.style.height = (s * 100) + '%';
  bar.style.background = s >= 0.7 ? '#22c55e' : s >= 0.4 ? '#eab308' : '#ef4444';
  bar.setAttribute('data-label', 'Q' + String(i+1).padStart(2,'0') + ': ' + s.toFixed(2));
  chart.appendChild(bar);
}});

const I18N = {{
  en: {{
    title: 'DL2 Text2SQL Agent Evaluation Report',
    subtitle: 'Agent: tencent_demo — Generated {now}',
    formula: '<strong>Combined Score</strong> = 0.4 × Data Match + 0.2 × Row Match + 0.15 × Text Sim + 0.15 × Struct Sim + 0.1 × Col Overlap',
    stat_total: 'Total Questions',
    stat_avg_combined: 'Avg Combined Score',
    stat_avg_data: 'Avg Data Match (40%)',
    stat_avg_row: 'Avg Row Match (20%)',
    stat_avg_text: 'Avg Text Sim (15%)',
    stat_avg_struct: 'Avg Struct Sim (15%)',
    stat_avg_col: 'Avg Col Overlap (10%)',
    stat_high: 'High (≥0.7)',
    stat_medium: 'Medium (0.4–0.7)',
    stat_low: 'Low (<0.4)',
    stat_errors: 'Errors',
    stat_avg_time: 'Avg Response Time',
    section_distribution: 'Score Distribution',
    section_summary: 'Summary Table',
    section_details: 'Detailed Results',
    th_question: 'Question',
    th_combined: 'Combined',
    th_data: 'Data (40%)',
    th_row: 'Row (20%)',
    th_text: 'Text (15%)',
    th_struct: 'Struct (15%)',
    th_col: 'Col (10%)',
    th_time: 'Time',
    th_status: 'Status',
    score_high: 'High',
    score_medium: 'Medium',
    score_low: 'Low',
    error: 'ERROR',
    error_label: 'Error:',
    benchmark_sql: 'Benchmark SQL',
    agent_sql: 'Agent SQL',
    benchmark_result: 'Benchmark Result',
    agent_result: 'Agent Result',
    rows: 'rows',
    no_sql: '(no SQL generated)',
    no_result: '(no result)',
    result_comparison: 'Result Comparison:',
    root_cause: 'Root Cause Analysis:',
    struct_details: 'Structural Details',
    component: 'Component',
    status: 'Status',
    footer: 'DL2 Text2SQL Benchmark Evaluation — {total} questions — {now}'
  }},
  zh: {{
    title: 'DL2 Text2SQL 智能体评估报告',
    subtitle: '智能体: tencent_demo — 生成时间 {now}',
    formula: '<strong>综合评分</strong> = 0.4 × 数据匹配 + 0.2 × 行数匹配 + 0.15 × 文本相似度 + 0.15 × 结构相似度 + 0.1 × 列重叠度',
    stat_total: '总题数',
    stat_avg_combined: '平均综合评分',
    stat_avg_data: '平均数据匹配 (40%)',
    stat_avg_row: '平均行数匹配 (20%)',
    stat_avg_text: '平均文本相似度 (15%)',
    stat_avg_struct: '平均结构相似度 (15%)',
    stat_avg_col: '平均列重叠度 (10%)',
    stat_high: '高分 (≥0.7)',
    stat_medium: '中等 (0.4–0.7)',
    stat_low: '低分 (<0.4)',
    stat_errors: '错误数',
    stat_avg_time: '平均响应时间',
    section_distribution: '分数分布',
    section_summary: '汇总表',
    section_details: '详细结果',
    th_question: '问题',
    th_combined: '综合',
    th_data: '数据 (40%)',
    th_row: '行数 (20%)',
    th_text: '文本 (15%)',
    th_struct: '结构 (15%)',
    th_col: '列 (10%)',
    th_time: '耗时',
    th_status: '状态',
    score_high: '高',
    score_medium: '中',
    score_low: '低',
    error: '错误',
    error_label: '错误:',
    benchmark_sql: '基准 SQL',
    agent_sql: '智能体 SQL',
    benchmark_result: '基准结果',
    agent_result: '智能体结果',
    rows: '行',
    no_sql: '(未生成 SQL)',
    no_result: '(无结果)',
    result_comparison: '结果对比:',
    root_cause: '根因分析:',
    struct_details: '结构详情',
    component: '组件',
    status: '状态',
    footer: 'DL2 Text2SQL 基准评估 — {total} 题 — {now}'
  }}
}};

let currentLang = 'en';

function setLang(lang) {{
  currentLang = lang;
  const texts = I18N[lang];
  document.querySelectorAll('[data-i18n]').forEach(el => {{
    const key = el.getAttribute('data-i18n');
    if (texts[key] !== undefined) {{
      if (key === 'formula') {{
        el.innerHTML = texts[key];
      }} else {{
        el.textContent = texts[key];
      }}
    }}
  }});
  document.querySelectorAll('.lang-btn').forEach(btn => {{
    btn.classList.toggle('active', btn.textContent.trim() === (lang === 'en' ? 'EN' : '中文'));
  }});
  document.documentElement.lang = lang === 'zh' ? 'zh-CN' : 'en';
}}
</script>
</body>
</html>"""


def main():
    results_path = os.path.abspath(RESULTS_FILE)
    if not os.path.exists(results_path):
        print(f"Error: {results_path} not found. Run run_eval.py first.")
        sys.exit(1)

    with open(results_path) as f:
        results = json.load(f)

    html_content = build_html(results)
    output_path = os.path.abspath(OUTPUT_FILE)
    with open(output_path, "w") as f:
        f.write(html_content)

    print(f"Report written to {output_path}")
    print(f"Total questions: {len(results)}")
    avg = sum(r['sql_score']['combined_score'] for r in results) / len(results) if results else 0
    print(f"Average combined score: {avg:.3f}")


if __name__ == "__main__":
    main()
