# DL2 Conversational Analytics Chat Web App — Design Spec

## Overview

A web app that provides a chat interface for interacting with the `tencent_demo` Conversational Analytics agent. Users can ask natural-language analytics questions about Dying Light 2 game data, view streamed responses including SQL, data tables, and Vega-Lite charts, and manage conversation history.

**Subdirectory:** `webapp/` within the existing `tencent_agent` project.

## Architecture

Single-service monorepo: React (Vite) frontend + FastAPI backend, deployed as one Cloud Run service.

- **Backend (Python/FastAPI):** Wraps the `google-cloud-geminidataanalytics` SDK. Manages conversations, streams agent responses as SSE, serves schema metadata.
- **Frontend (React/Vite):** Chat UI with sidebar. Renders streaming responses incrementally. Displays Vega-Lite charts via `vega-embed`.
- **Deployment:** Multi-stage Dockerfile — stage 1 builds React static assets, stage 2 bundles them into the FastAPI image. Single Cloud Run service.
- **Auth:** Application Default Credentials (ADC) on the Cloud Run service account. No user-facing authentication.

## Agent Configuration

Hardcoded to `tencent_demo`:
- Agent ID: `agent_24cb3d6b-4eab-4b1c-9895-1a0b8fb9cd30`
- Project: `lufeng-demo`
- Location: `global`

## Project Structure

```
webapp/
  backend/
    app.py              # FastAPI app — API routes, SSE streaming, static file mount
    ca_client.py        # CA SDK wrapper — conversation CRUD, chat, schema queries
    requirements.txt    # fastapi, uvicorn, sse-starlette, google-cloud-geminidataanalytics
  frontend/
    src/
      App.jsx           # Root layout — sidebar + chat area
      components/
        Sidebar.jsx     # Conversation list + schema browser
        ChatWindow.jsx  # Message list + input bar
        Message.jsx     # Single agent message — assembles sub-components
        ThinkingBlock.jsx  # Collapsible thinking/reasoning display
        ChartBlock.jsx  # Vega-Lite chart via vega-embed
        DataTable.jsx   # Scrollable query result table
        SchemaTree.jsx  # Expandable table → columns tree
        SampleQuestions.jsx  # 3 starter question cards for new conversations
      App.css
    index.html
    vite.config.js
    package.json
  Dockerfile            # Multi-stage build
  deploy.sh             # gcloud run deploy script
```

## Backend API

All endpoints under `/api/`. Static frontend files served from root `/`.

### Endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/conversations` | List 10 most recent conversations |
| POST | `/api/conversations` | Create a new conversation |
| PATCH | `/api/conversations/{id}` | Rename a conversation (update display_name) |
| GET | `/api/conversations/{id}/messages` | Load message history for a conversation |
| POST | `/api/conversations/{id}/chat` | Send a message, return SSE stream |
| GET | `/api/schema` | Return agent's tables + columns (cached in memory) |

### Conversation Management

Uses the SDK's stateful conversation support:

- **Create:** `data_chat_client.create_conversation()` with `agents=[agent_resource_name]`
- **List:** `data_chat_client.list_conversations()` — returns most recent conversations. Backend filters/sorts to return the 10 newest.
- **Messages:** `data_chat_client.list_messages()` — returns full message history for a conversation.
- **Rename:** Store conversation display names in a backend-side `conversations_meta.json` file keyed by conversation ID. This avoids a dependency on whether the SDK `Conversation` proto has a writable `display_name` field.
- **Default title:** First user message, truncated to 50 characters.

### Chat Streaming (SSE)

`POST /api/conversations/{id}/chat` accepts `{"message": "..."}` and returns an SSE stream.

The frontend uses `fetch()` with a `ReadableStream` reader to consume the SSE response (not native `EventSource`, which only supports GET). Backend sets `Content-Type: text/event-stream` and flushes each event as it arrives from the SDK.

Backend calls `data_chat_client.chat()` with `conversation_reference` pointing to the conversation ID. The SDK returns a stream of `Message` objects, which the backend translates to typed SSE events:

```
event: thinking
data: {"summary": "Analyzing user data...", "detail": "Full reasoning text..."}

event: data
data: {"generated_sql": "SELECT ...", "result": {"fields": ["col1", "col2"], "rows": [{"col1": "v1", "col2": "v2"}]}}

event: chart
data: {"vega_config": {<Vega-Lite JSON spec>}}

event: final
data: {"text": "The analysis shows..."}

event: error
data: {"message": "Agent did not return results"}

event: done
data: {}
```

Mapping from SDK response chunks:
- `system_message.text` with `TextType.THOUGHT` → `thinking` event (parts[0] = summary, parts[1] = full detail)
- `system_message.data` with `generated_sql` and/or `result` → `data` event
- `system_message.chart` with `vega_config` → `chart` event (proto MapComposite converted to native dict)
- `system_message.text` with `TextType.FINAL_RESPONSE` → `final` event

### Schema Endpoint

`GET /api/schema` returns the agent's tables and their columns.

Implementation:
1. Call `DataAgentServiceClient.get_data_agent()` to retrieve datasource references.
2. Query BigQuery `INFORMATION_SCHEMA.COLUMNS` for each referenced table to get column names and types.
3. Cache the result in memory (schema changes infrequently).

Response format:
```json
{
  "tables": [
    {
      "name": "dl2_ps_plus_players",
      "columns": [
        {"name": "userId", "type": "STRING"},
        {"name": "purchaseDate", "type": "TIMESTAMP"}
      ]
    }
  ]
}
```

## Frontend Components

### Layout

Two-panel layout:
- **Sidebar** (fixed 300px, left): conversation list + schema browser
- **Chat area** (fills remaining width): message list + input bar

### Sidebar (`Sidebar.jsx`)

**Top section — Conversations:**
- "New Chat" button at the top
- List of 10 recent conversations, each showing:
  - Conversation title (editable — click pencil icon to rename inline)
  - Timestamp
- Active conversation highlighted
- Clicking a conversation loads its message history

**Bottom section — Schema Browser (`SchemaTree.jsx`):**
- Collapsible "Tables" section
- Each table name is expandable → shows column name + data type pairs
- Data fetched from `/api/schema` on mount, cached

### Chat Area (`ChatWindow.jsx`)

**Empty state (new conversation):**
Three sample question cards centered in the chat area (`SampleQuestions.jsx`):
1. "What questions may I ask?"
2. "What is the daily active user count by platform for the last 30 days?"
3. "Show me the monthly pay rate and ARPPU across all platforms"

Clicking a card sends that question as the first message. Cards disappear once the first message is sent.

**Active conversation:**
- Scrollable message list, auto-scrolls to bottom on new content
- User messages: right-aligned bubbles
- Agent messages: left-aligned blocks (see Message anatomy below)
- Fixed input bar at bottom: text input + send button, disabled while streaming

### Agent Message Anatomy (`Message.jsx`)

Each agent response is rendered as a vertical stack of sub-components, appearing incrementally as SSE events arrive:

```
┌─────────────────────────────────────┐
│ ▶ Thinking...          (collapsed)  │  ← ThinkingBlock
│ 🤔 Asking BigQuery nicely...        │  ← Fun status text (while waiting)
├─────────────────────────────────────┤
│ SELECT user, COUNT(*)...            │  ← SQL code block
├─────────────────────────────────────┤
│ ┌─────┬──────┬───────┐             │
│ │ col │ col  │ col   │             │  ← DataTable
│ └─────┴──────┴───────┘             │
├─────────────────────────────────────┤
│ [═══ Vega-Lite Chart ═══]          │  ← ChartBlock
├─────────────────────────────────────┤
│ The analysis shows that...          │  ← Final response text
└─────────────────────────────────────┘
```

### ThinkingBlock (`ThinkingBlock.jsx`)

- Collapsed by default, expandable on click
- While agent is still processing (between `thinking` and `done` events), shows rotating fun status messages below the collapsed block, cycling every 2-3 seconds:
  - "Crunching numbers at the speed of light..."
  - "Asking BigQuery nicely..."
  - "Counting all the zombies..."
  - "Bribing the database with cookies..."
  - "Teaching SQL to a parrot..."
  - "Rolling a D20 for query optimization..."
  - "Summoning the data spirits..."
- Fun text disappears once real results arrive
- Expanding the block shows the full agent reasoning text

### ChartBlock (`ChartBlock.jsx`)

- Receives Vega-Lite JSON spec from the `chart` SSE event
- Renders using the `vega-embed` npm package: `vegaEmbed(containerRef, spec)`
- Charts are interactive out of the box (hover tooltips, zoom)

### DataTable (`DataTable.jsx`)

- Renders query result rows in a scrollable table
- Max height ~400px with vertical scroll for many rows
- Horizontal scroll for wide tables

## Error Handling

- **Agent returns no results:** If SSE stream completes with no data/chart/final events, show: "Agent didn't return results. Try asking again." with a retry button.
- **SSE connection drops:** Show error indicator on the message with a retry option.
- **API errors (500, network):** Toast notification with error description.
- **Long tables:** Scrollable container (400px max height, horizontal scroll for wide tables).

## Deployment

Multi-stage Dockerfile:
- **Stage 1 (node):** `npm install && npm run build` in `frontend/`
- **Stage 2 (python):** Install Python deps, copy built frontend assets into a `static/` directory, run FastAPI via uvicorn

`deploy.sh`:
```bash
gcloud run deploy dl2-chat-app \
  --source webapp/ \
  --project lufeng-demo \
  --region us-central1 \
  --allow-unauthenticated
```

FastAPI mounts the built React assets at `/` using `StaticFiles` with `html=True`, so all non-`/api/` routes serve the SPA.

## Styling

Dark theme consistent with the existing eval report:
- Background: `#0f172a`, cards: `#1e293b`, borders: `#334155`
- Text: `#e2e8f0`, muted: `#94a3b8`, accent: `#3b82f6`
- Font: Inter / system-ui sans-serif

## Out of Scope

- User authentication / multi-user support
- Agent selection (hardcoded to tencent_demo)
- Conversation deletion from UI
- Message editing
- File upload
- Export/download of results
