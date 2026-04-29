# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What This Is

React frontend for the DL2 Conversational Analytics chat web app. Communicates with a FastAPI backend (at `webapp/backend/`) that wraps the `google-cloud-geminidataanalytics` SDK to chat with the `tencent_demo` CA agent. Deployed together as a single Cloud Run service.

## Commands

```bash
# Development (proxies /api to localhost:8080 — start the backend first)
npm run dev

# Production build (outputs to ../static/, served by FastAPI)
npm run build

# Start backend (run from repo root: /work/tencent_agent)
python3 -m uvicorn webapp.backend.app:app --host 0.0.0.0 --port 8080

# Deploy to Cloud Run (builds Docker image with multi-stage: node→python)
cd webapp && bash deploy.sh
```

No test suite or linter is configured.

## Architecture

**Build pipeline:** Vite builds to `../static/`, which FastAPI serves via `StaticFiles(directory=STATIC_DIR, html=True)` mounted at `/`. In Docker, the same layout is recreated with a multi-stage build.

**Data flow:** User message → `POST /api/conversations/{id}/chat` → backend streams SSE (`text/event-stream`) → frontend parses with `ReadableStream` reader, not `EventSource` (POST not supported by EventSource). Each SSE event has `event: {type}\ndata: {json}\n\n` format. Event types: `thinking`, `data`, `chart`, `final`, `error`, `done`.

**State management:** Plain React `useState`/`useCallback`. No state library. Theme preference persisted in `localStorage`. Conversation titles persisted in `backend/conversations_meta.json` (not in the CA API).

**Key patterns:**
- `streamingRef` (useRef) guards against the message-loading useEffect overwriting state during active SSE streaming
- After SSE completes, a fallback reloads messages from `GET /api/conversations/{id}/messages` if no content events were received (works around SSE rendering issues behind Cloud Run proxy)
- `list_conversations` filters by `AGENT_RESOURCE` to show only conversations belonging to the `tencent_demo` agent
- Optimistic UI updates for conversation deletion

## Component Responsibilities

- `App.jsx` — Layout shell, conversation CRUD, theme state, passes callbacks down
- `ChatWindow.jsx` — SSE streaming, message state, input bar. This is the most complex component
- `Message.jsx` — Routes message parts to sub-components by type
- `SqlBlock.jsx` — Tokenizer-based SQL syntax highlighter with `dangerouslySetInnerHTML`. Uses a proper lexer (not regex-replace) to avoid placeholder corruption
- `ChartBlock.jsx` — Vega-Lite chart rendering with theme-aware colors, fullscreen modal
- `ThinkingBlock.jsx` — Collapsible thinking steps with streaming status messages
- `Sidebar.jsx` — Conversation list with date grouping, rename/delete, theme toggle, schema tree

## CSS

Single `App.css` file with CSS custom properties. Dark theme is `:root` default; light theme uses `[data-theme="light"]` selector on `<html>`. All colors reference `var(--*)` tokens.

## API Endpoints (backend)

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/api/health` | Health check |
| GET | `/api/conversations` | List conversations (filtered by agent) |
| POST | `/api/conversations` | Create conversation |
| PATCH | `/api/conversations/{id}` | Rename (local metadata only) |
| DELETE | `/api/conversations/{id}` | Delete via CA SDK + local metadata |
| GET | `/api/conversations/{id}/messages` | Load message history |
| POST | `/api/conversations/{id}/chat` | SSE streaming chat |
| GET | `/api/schema` | Agent's BigQuery table schemas |

## Gotchas

- `conv_id` is validated with regex `^[a-zA-Z0-9_-]+$` on all endpoints to prevent path traversal
- The CA SDK returns `StorageMessage` objects from `list_messages` — access `.message` to get the inner `Message` with `.user_message`/`.system_message`
- SDK returns messages newest-first and stores each streaming chunk as a separate message; `ca_client.list_messages()` reverses and groups consecutive agent messages
- Vega chart proto values need recursive conversion from `MapComposite`/`RepeatedComposite` to plain Python dicts/lists (`_convert_proto_value`)
- CA agent has a 1000-row result limit; for time-series queries ensure `days × platforms < 1000`
