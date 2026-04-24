# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Purpose

Text2SQL agent training data, evaluation pipeline, and BigQuery schema definitions for Dying Light 2 (DL2) game analytics. The project has two main goals:
1. Translate natural-language analytics questions into BigQuery SQL against 7 tables in the `lufeng-demo.tencent_game` dataset
2. Evaluate and iteratively improve a Conversational Analytics (CA) agent (`tencent_demo`) by comparing its SQL output against a curated benchmark

## Repository Structure

- `source/` — Original reference materials: table schemas (`schema/`), enriched metadata (`schema_enriched_reference.md`), golden queries (`golden_query.md`), and benchmark (`thoth_text2sql_benchmark.md`)
- `schemas/` — BigQuery `CREATE TABLE` DDL (01-07), target: `lufeng-demo.tencent_game.*`
- `business_context.md` — **Agent system instruction** (~23K chars): metrics catalog, dimensions, segmentation rules, join patterns, event calendar, synonym mappings, output conventions. Pushed to the CA agent via `eval/update_agent.py`. Backup at `business_context.md.bak` for rollback.
- `business_context_compact.md` — Copy of the compacted version for reference
- `mock_data/` — CSV files and `load_all.sh` loader (50 users, cross-table consistent)
- `generate_mock_data.py` — Produces all mock CSV data deterministically (`random.seed(42)`)
- `refine_benchmark.py` — Parses source benchmark, replaces table names, runs queries, writes `text2sql_benchmark_refined.md`
- `golden_query_refined.md` — 8 golden queries with table names updated to `lufeng-demo.tencent_game.*`
- `text2sql_benchmark_refined.md` — 30 benchmark entries (question/SQL/result) validated against BigQuery
- `eval/` — Evaluation pipeline (see below)

## Eval Pipeline (`eval/`)

The eval pipeline connects to the `tencent_demo` CA agent, submits benchmark questions, and compares agent output against expected SQL/results.

| File | Purpose |
|---|---|
| `run_eval.py` | Submit 30 benchmark questions to CA agent, compute SQL similarity scores, write `eval_results.json` |
| `generate_report.py` | Build `report.html` from `eval_results.json` — combined score with 5-component breakdown, score distribution chart, side-by-side SQL/result comparison, root cause analysis for low-scoring questions, EN/中文 language toggle |
| `update_agent.py` | Push `business_context.md` as the agent's system instruction via CA API |
| `server.py` + `Dockerfile` | Serve `report.html` on Cloud Run |
| `deploy.sh` | Deploy report to Cloud Run (`dl2-eval-report` service) |

### Eval Commands

```bash
# Run full evaluation (30 questions, ~20-40min)
python3 eval/run_eval.py

# Run specific questions only (merges into existing eval_results.json)
python3 eval/run_eval.py --questions 5,18,23

# Generate HTML report from results
python3 eval/generate_report.py

# Update agent system instruction from business_context.md
python3 eval/update_agent.py              # apply
python3 eval/update_agent.py --dry-run    # preview diff
python3 eval/update_agent.py --show-current

# Deploy report to Cloud Run
bash eval/deploy.sh
```

### Combined Score Formula

`0.4 × data_match + 0.2 × row_match + 0.15 × text_sim + 0.15 × struct_sim + 0.1 × col_overlap`

- **data_match** (40%): Cell-by-cell comparison with key-based row alignment (matches on date/label columns, falls back to positional). Fuzzy value matching: NULL≈0, date normalization (`Jan-24`↔`2024-01`), 0.1% numeric tolerance
- **row_match** (20%): `min(benchmark_rows, agent_rows) / max(...)`
- **text_sim** (15%): Normalized SQL text similarity
- **struct_sim** (15%): SQL structural similarity (tables, aggregations, clauses)
- **col_overlap** (10%): Column name overlap with case-insensitive + substring matching

### Report i18n

`generate_report.py` uses `data-i18n="key"` attributes on all translatable HTML elements. The JS `I18N` object at the bottom of the template has `en` and `zh` dictionaries keyed by those attribute values. `setLang('zh')` walks all `[data-i18n]` elements and swaps their text content. To add a new translatable string: add `data-i18n="my_key"` to the element, then add entries in both `I18N.en` and `I18N.zh`.

### Known Issues

- **Transient agent failures**: The CA agent occasionally returns 0 rows / no SQL. Retry the question with `--questions <num>`. Some questions may fail 4-5 times consecutively before succeeding — this is agent-side, not a code bug.
- **BQ job SQL fallback**: When the agent uses pre-configured example queries, `generated_sql` is empty. SQL is extracted from BQ job metadata via `bq show -j <job_id>`.
- **1000-row CA agent limit**: The agent truncates results at 1000 rows. For time-series by platform, ensure `days × platforms < 1000` by narrowing the date range.
- **Column name match is low priority**: Differences in column aliases (e.g., `dtstatdate` vs `activity_date`) have minimal impact on real analytics value. Focus optimization effort on data match and row match instead.

### Eval-Improve Workflow

1. Run eval → identify low-scoring questions
2. Analyze agent SQL vs benchmark SQL to find root cause (missing domain rule, ambiguous question, etc.)
3. Write root cause analysis into `eval_results.json` (via the `analysis` field) for any question scoring < 0.7 — this renders in the report
4. Update `business_context.md` with clearer instructions
4. Push update: `python3 eval/update_agent.py`
5. Re-test specific questions: `python3 eval/run_eval.py --questions <num>`
6. If agent returns 0 rows, retry 2-3 times before investigating — transient failures are common
7. If the question text itself is misaligned with mock data dates, update `text2sql_benchmark_refined.md`
8. When benchmark column names or aliases change, update both the SQL and result table in the benchmark
9. After changes, run full eval and deploy: `python3 eval/run_eval.py && python3 eval/generate_report.py && bash eval/deploy.sh`

## CA Agent Configuration

- **Agent name:** `tencent_demo`
- **Agent ID:** `agent_24cb3d6b-4eab-4b1c-9895-1a0b8fb9cd30`
- **Project:** `lufeng-demo`, Location: `global`
- **SDK:** `google-cloud-geminidataanalytics` (pip package)
- **API pattern:** Stateless chat via `DataChatServiceClient().chat()` — streaming response with `text` (THOUGHT/FINAL_RESPONSE), `data` (generated_sql, result), `chart` chunks

## Tables (all in `lufeng-demo.tencent_game`)

| Table | Key Use | Partition |
|---|---|---|
| `dl2_ps_plus_players` | PSN Free vs Paid user classification | `conversionDate` |
| `quests` | Quest completion events | `timestamp` |
| `session_created` | Session/playtime tracking | `timestamp` |
| `ods_dl2_igc_d` | In-game currency / payment data | `dtstatdate` |
| `dim_quest_objective_info` | Quest dimension lookup (quest_order thresholds) | unpartitioned |
| `dwd_dl2_player_active_d` | Daily player activity | `dtstatdate` |
| `dwm_dl2_full_register_and_active_d_nologinchannel` | Registration, retention bitmaps, cohort snapshots | `dtstatdate`, clustered by `os` |

## Key Domain Concepts

- **User key alignment**: `openid` (dwd/dwm tables) = `userId` (dl2_ps_plus_players) = `user` (quests/session_created/ods_dl2_igc_d)
- **Platform classification**: Derived from `os` field (11/12 = PSN) cross-referenced with `dl2_ps_plus_players` to split PSN Free vs PSN Paid; Xbox (2/21), Steam (5), Other are separate
- **PSN Free data**: Only available from 2024-11-19 onward (`DATE(purchaseDate) >= '2024-11-19'`)
- **DWM cbitmap fields**: `cbitmap` is a 180-char string where position 1 = snapshot date (dtstatdate), position N = N-1 days before snapshot; `'1'` = active, `'0'` = inactive
- **DWM os issues**: `os=255` is an aggregate row (always exclude); `os=0` is a flawed/fallback value (deprioritize via `ROW_NUMBER` dedup)
- **DWM filters**: Standard queries use `lang_type = '255' AND user_type = '255'` to select aggregate slices
- **DWM snapshot date**: Must be >= `end_date` of the analysis window to capture all relevant users
- **Date formats**: DWM `register_date` is INT64 (`YYYYMMDD`); use `PARSE_DATE('%Y%m%d', CAST(... AS STRING))` to convert

## BigQuery Commands

```bash
# Create dataset and tables
bq mk --project_id=lufeng-demo --dataset tencent_game
for f in schemas/0*.sql; do bq query --project_id=lufeng-demo --use_legacy_sql=false < "$f"; done

# Generate and load mock data
python3 generate_mock_data.py
bash mock_data/load_all.sh

# Verify row counts
bq query --project_id=lufeng-demo --use_legacy_sql=false \
  "SELECT table_id, row_count FROM \`lufeng-demo.tencent_game.__TABLES__\`"

# Run a single query
bq query --project_id=lufeng-demo --use_legacy_sql=false --format=prettyjson "SELECT ..."
```

## Mock Data Design

`generate_mock_data.py` produces data for 50 users across 5 platform groups (10 PSN Free, 8 PSN Paid, 10 Xbox, 14 Steam, 8 Other):
- Activity spans 2024-01-01 to 2026-01-24
- DWM snapshots on 7 key dates: 2024-11-18, 2024-11-20, 2024-12-09, 2024-12-31, 2025-01-02, 2025-07-15, 2025-11-20
- cbitmaps derived from actual DWD activity for cross-table consistency
- 16 payers with `category='DL Points'`; 9 users have NG+ sessions
- os=255 and os=0 rows included to test exclusion/dedup logic
