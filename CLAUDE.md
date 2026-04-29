# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Purpose

Text2SQL agent training data, evaluation pipeline, chat web app, and BigQuery schema definitions for Dying Light 2 (DL2) game analytics. The project has three main parts:
1. **CA Agent creation** — `create_agent.py` creates Conversational Analytics agents from a YAML config with data sources, system instruction, and verified queries
2. **Chat Web App** (`webapp/`) — React + FastAPI app for interactive conversations with the CA agent, deployed on Cloud Run
3. **Eval Pipeline** (`eval/`) — Evaluate and iteratively improve the agent by comparing SQL output against a curated benchmark of 30 questions

## Repository Structure

- `create_agent.py` + `agent_config.yaml` — Agent creation script and config (see Agent Creation below)
- `webapp/` — Chat web app: React frontend + FastAPI backend (see Web App below)
- `eval/` — Evaluation pipeline (see Eval Pipeline below)
- `business_context.md` — **Agent system instruction** (~23K chars): metrics catalog, dimensions, segmentation rules, join patterns, event calendar, synonym mappings, output conventions. Pushed to the CA agent via `eval/update_agent.py`. Backup at `business_context.md.bak` for rollback.
- `schemas/` — BigQuery `CREATE TABLE` DDL (01-07), target: `lufeng-demo.tencent_game.*`
- `golden_query_refined.md` — 8 golden queries (question + SQL pairs) loaded as agent `example_queries`
- `text2sql_benchmark_refined.md` — 30 benchmark entries (question/SQL/result) validated against BigQuery
- `mock_data/` — CSV files and `load_all.sh` loader (50 users, cross-table consistent)
- `generate_mock_data.py` — Produces all mock CSV data deterministically (`random.seed(42)`)
- `source/` — Original reference materials: table schemas, enriched metadata, golden queries, benchmark

## Agent Creation

`create_agent.py` creates a CA agent from `agent_config.yaml`. The config defines project, display name, BigQuery data sources, instruction file, and verified queries file. The script creates the agent via `DataAgentServiceClient().create_data_agent_sync()` and writes the resulting agent ID back to the config.

```bash
python3 create_agent.py                          # create agent from agent_config.yaml
python3 create_agent.py --config my_config.yaml  # custom config
python3 create_agent.py --dry-run                # preview without creating
```

Config structure: `project` and `location` are top-level; `datasources` list has `dataset_id` + `table_id` per table (project_id inherited from top-level `project`); `instruction_file` points to the system instruction markdown; `verified_queries_file` points to a markdown file with `## ` sections containing `**Question:**` and `` ```sql `` blocks.

## Web App (`webapp/`)

React + FastAPI chat app for the DL2 CA agent, deployed as a single Cloud Run service (`dl2-chat-app`).

### Commands

```bash
# Frontend dev (proxies /api to localhost:8080 — start backend first)
cd webapp/frontend && npm run dev

# Start backend (from repo root)
python3 -m uvicorn webapp.backend.app:app --host 0.0.0.0 --port 8080

# Production build (frontend outputs to webapp/static/, served by FastAPI)
cd webapp/frontend && npm run build

# Deploy to Cloud Run
cd webapp && bash deploy.sh
```

No test suite or linter is configured.

### Architecture

**Build pipeline:** Vite builds to `webapp/static/`, which FastAPI serves via `StaticFiles`. Docker multi-stage: `node:22-slim` (build) → `python:3.13-slim` (serve).

**Data flow:** User message → `POST /api/conversations/{id}/chat` → backend streams SSE via `ReadableStream` reader (not `EventSource`, because POST). SSE event types: `thinking`, `data`, `chart`, `final`, `followup`, `error`, `done`.

**Backend (`webapp/backend/`):**
- `app.py` — FastAPI routes (8 endpoints: health, conversations CRUD, messages, chat SSE, schema)
- `ca_client.py` — All CA SDK, BigQuery, and GCS interactions. Conversation titles stored in GCS (`gs://lufeng-demo/dl2-chat-app/conversations_meta.json`), not in the CA API. Agent ID is hardcoded here.

**Frontend (`webapp/frontend/src/`):**
- `App.jsx` — Layout shell, conversation CRUD, theme state
- `ChatWindow.jsx` — SSE streaming, message state, input bar (most complex component). Uses `streamingRef` to prevent message-loading useEffect from overwriting state during active SSE.
- `Message.jsx` — Routes message parts to sub-components by `type` field. Uses `react-markdown` with `remark-gfm` for final text rendering.
- `i18n.jsx` — React Context i18n (EN/中文). `useI18n()` hook returns `{ lang, setLang, t }`. Language persisted to `localStorage` key `dl2-lang`.
- Single `App.css` with CSS custom properties. Dark theme is `:root` default; light theme via `[data-theme="light"]`.

### API Endpoints

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/api/conversations` | List conversations (filtered by agent) |
| POST | `/api/conversations` | Create conversation |
| PATCH | `/api/conversations/{id}` | Rename (GCS metadata only) |
| DELETE | `/api/conversations/{id}` | Delete via CA SDK + GCS metadata |
| GET | `/api/conversations/{id}/messages` | Load message history |
| POST | `/api/conversations/{id}/chat` | SSE streaming chat |
| GET | `/api/schema` | Agent's BigQuery table schemas |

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

- **Project:** `lufeng-demo`, Location: `global`
- **SDK:** `google-cloud-geminidataanalytics` (pip package)
- **API pattern:** Streaming chat via `DataChatServiceClient().chat()` — response chunks with `text` (THOUGHT/FINAL_RESPONSE/TEXT_TYPE_UNSPECIFIED), `data` (generated_sql, result), `chart`

Two agents exist:

| Agent | ID | Used by |
|---|---|---|
| `tencent_demo` | `agent_24cb3d6b-4eab-4b1c-9895-1a0b8fb9cd30` | `webapp/backend/ca_client.py`, `eval/run_eval.py`, `eval/update_agent.py` (hardcoded) |
| `dlc_demo` | `gda-c6dc5a37-4992-4a47-b497-3929ba4da741` | `agent_config.yaml` (created by `create_agent.py`) |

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
