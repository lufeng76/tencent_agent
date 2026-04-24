# DL2 CA Chat Web App Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a React + FastAPI chat web app for conversing with the `tencent_demo` Conversational Analytics agent, deployed as a single Cloud Run service.

**Architecture:** FastAPI backend wraps the `google-cloud-geminidataanalytics` SDK for conversation management and streaming chat. React (Vite) frontend provides a two-panel UI — sidebar with conversations + schema browser, and a chat area with streaming response rendering including Vega-Lite charts. Multi-stage Docker build deploys both as one Cloud Run service.

**Tech Stack:** Python 3.13, FastAPI, uvicorn, sse-starlette, google-cloud-geminidataanalytics 0.12.0, google-cloud-bigquery 3.20.1, React 18, Vite, vega-embed

**Spec:** `docs/superpowers/specs/2026-04-24-ca-chat-webapp-design.md`

---

### Task 1: Scaffold backend with health check

**Files:**
- Create: `webapp/backend/app.py`
- Create: `webapp/backend/ca_client.py`
- Create: `webapp/backend/requirements.txt`

- [ ] **Step 1: Create requirements.txt**

```
fastapi==0.115.12
uvicorn[standard]==0.34.3
sse-starlette==2.3.6
google-cloud-geminidataanalytics==0.12.0
google-cloud-bigquery==3.20.1
```

- [ ] **Step 2: Create ca_client.py with agent config**

```python
from google.cloud import geminidataanalytics
from google.cloud import bigquery

PROJECT = "lufeng-demo"
LOCATION = "global"
AGENT_ID = "agent_24cb3d6b-4eab-4b1c-9895-1a0b8fb9cd30"
AGENT_RESOURCE = f"projects/{PROJECT}/locations/{LOCATION}/dataAgents/{AGENT_ID}"
PARENT = f"projects/{PROJECT}/locations/{LOCATION}"

_chat_client = None
_agent_client = None
_bq_client = None


def get_chat_client():
    global _chat_client
    if _chat_client is None:
        _chat_client = geminidataanalytics.DataChatServiceClient()
    return _chat_client


def get_agent_client():
    global _agent_client
    if _agent_client is None:
        _agent_client = geminidataanalytics.DataAgentServiceClient()
    return _agent_client


def get_bq_client():
    global _bq_client
    if _bq_client is None:
        _bq_client = bigquery.Client(project=PROJECT)
    return _bq_client
```

- [ ] **Step 3: Create app.py with health check endpoint**

```python
import os

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="DL2 CA Chat")


@app.get("/api/health")
def health():
    return {"status": "ok"}


STATIC_DIR = os.path.join(os.path.dirname(__file__), "..", "static")
if os.path.isdir(STATIC_DIR):
    app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
```

- [ ] **Step 4: Verify backend starts**

Run from the project root:
```bash
cd webapp && pip install -r backend/requirements.txt && cd ..
uvicorn webapp.backend.app:app --host 0.0.0.0 --port 8080
```

In another terminal:
```bash
curl http://localhost:8080/api/health
```

Expected: `{"status":"ok"}`

- [ ] **Step 5: Commit**

```bash
git add webapp/backend/
git commit -m "feat(webapp): scaffold FastAPI backend with health check"
```

---

### Task 2: Implement conversation management endpoints

**Files:**
- Modify: `webapp/backend/ca_client.py`
- Modify: `webapp/backend/app.py`
- Create: `webapp/backend/conversations_meta.json`

- [ ] **Step 1: Add conversation CRUD to ca_client.py**

Append to `webapp/backend/ca_client.py`:

```python
import json
import os

META_FILE = os.path.join(os.path.dirname(__file__), "conversations_meta.json")


def _load_meta():
    if os.path.exists(META_FILE):
        with open(META_FILE) as f:
            return json.load(f)
    return {}


def _save_meta(meta):
    with open(META_FILE, "w") as f:
        json.dump(meta, f, indent=2)


def create_conversation():
    client = get_chat_client()
    conversation = geminidataanalytics.Conversation()
    conversation.agents = [AGENT_RESOURCE]
    request = geminidataanalytics.CreateConversationRequest(
        parent=PARENT,
        conversation=conversation,
    )
    resp = client.create_conversation(request=request)
    conv_id = resp.name.split("/")[-1]
    return {
        "id": conv_id,
        "name": resp.name,
        "title": "New Chat",
        "create_time": resp.create_time.isoformat() if resp.create_time else None,
        "last_used_time": resp.last_used_time.isoformat() if resp.last_used_time else None,
    }


def list_conversations(page_size=10):
    client = get_chat_client()
    request = geminidataanalytics.ListConversationsRequest(
        parent=PARENT,
        page_size=page_size,
    )
    meta = _load_meta()
    results = []
    for conv in client.list_conversations(request=request):
        conv_id = conv.name.split("/")[-1]
        title = meta.get(conv_id, {}).get("title", "New Chat")
        results.append({
            "id": conv_id,
            "name": conv.name,
            "title": title,
            "create_time": conv.create_time.isoformat() if conv.create_time else None,
            "last_used_time": conv.last_used_time.isoformat() if conv.last_used_time else None,
        })
    results.sort(key=lambda c: c["last_used_time"] or c["create_time"] or "", reverse=True)
    return results[:page_size]


def rename_conversation(conv_id, new_title):
    meta = _load_meta()
    meta.setdefault(conv_id, {})["title"] = new_title
    _save_meta(meta)
    return {"id": conv_id, "title": new_title}


def list_messages(conv_id):
    client = get_chat_client()
    conv_name = f"{PARENT}/conversations/{conv_id}"
    request = geminidataanalytics.ListMessagesRequest(parent=conv_name)
    messages = []
    for msg in client.list_messages(request=request):
        entry = {
            "message_id": msg.message_id,
            "timestamp": msg.timestamp.isoformat() if msg.timestamp else None,
        }
        if msg.user_message and msg.user_message.text:
            entry["role"] = "user"
            entry["text"] = msg.user_message.text
        elif msg.system_message:
            entry["role"] = "agent"
            entry["parts"] = _parse_system_message(msg.system_message)
        messages.append(entry)
    return messages


def _parse_system_message(sm):
    parts = []
    if sm.text:
        text_type = sm.text.text_type
        text_content = "\n".join(str(p) for p in sm.text.parts) if sm.text.parts else ""
        if text_type == geminidataanalytics.TextMessage.TextType.THOUGHT:
            summary = str(sm.text.parts[0]) if len(sm.text.parts) > 0 else ""
            detail = str(sm.text.parts[1]) if len(sm.text.parts) > 1 else summary
            parts.append({"type": "thinking", "summary": summary, "detail": detail})
        elif text_type == geminidataanalytics.TextMessage.TextType.FINAL_RESPONSE:
            parts.append({"type": "final", "text": text_content})
    if sm.data:
        data_part = {}
        if sm.data.generated_sql:
            data_part["generated_sql"] = sm.data.generated_sql
        if sm.data.result and sm.data.result.data:
            fields = [f.name for f in sm.data.result.schema.fields]
            rows = []
            for row in sm.data.result.data:
                row_dict = {}
                for field in fields:
                    val = row.get(field)
                    row_dict[field] = str(val) if val is not None else None
                rows.append(row_dict)
            data_part["result"] = {"fields": fields, "rows": rows}
        if data_part:
            parts.append({"type": "data", **data_part})
    if sm.chart and sm.chart.result and sm.chart.result.vega_config:
        vega = _convert_proto_value(sm.chart.result.vega_config)
        parts.append({"type": "chart", "vega_config": vega})
    return parts


def _convert_proto_value(value):
    """Recursively convert proto MapComposite/RepeatedComposite to native Python types."""
    from proto.marshal.collections.maps import MapComposite
    from proto.marshal.collections.repeated import RepeatedComposite

    if isinstance(value, MapComposite):
        return {k: _convert_proto_value(v) for k, v in value.items()}
    elif isinstance(value, RepeatedComposite):
        return [_convert_proto_value(v) for v in value]
    elif isinstance(value, dict):
        return {k: _convert_proto_value(v) for k, v in value.items()}
    elif isinstance(value, list):
        return [_convert_proto_value(v) for v in value]
    else:
        return value
```

- [ ] **Step 2: Add conversation API routes to app.py**

Add these imports and routes to `webapp/backend/app.py`:

```python
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from webapp.backend import ca_client


class RenameRequest(BaseModel):
    title: str


@app.get("/api/conversations")
def get_conversations():
    try:
        return ca_client.list_conversations()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/conversations")
def create_conversation():
    try:
        return ca_client.create_conversation()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.patch("/api/conversations/{conv_id}")
def rename_conversation(conv_id: str, body: RenameRequest):
    return ca_client.rename_conversation(conv_id, body.title)


@app.get("/api/conversations/{conv_id}/messages")
def get_messages(conv_id: str):
    try:
        return ca_client.list_messages(conv_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

- [ ] **Step 3: Create empty conversations_meta.json**

```json
{}
```

- [ ] **Step 4: Verify conversation endpoints**

Start the server and test:
```bash
# Create a conversation
curl -X POST http://localhost:8080/api/conversations

# List conversations (should show the one just created)
curl http://localhost:8080/api/conversations

# Rename it (replace CONV_ID with the id from create response)
curl -X PATCH http://localhost:8080/api/conversations/CONV_ID \
  -H "Content-Type: application/json" \
  -d '{"title": "Test Chat"}'

# List again — title should be "Test Chat"
curl http://localhost:8080/api/conversations
```

- [ ] **Step 5: Commit**

```bash
git add webapp/backend/
git commit -m "feat(webapp): add conversation CRUD endpoints"
```

---

### Task 3: Implement streaming chat endpoint

**Files:**
- Modify: `webapp/backend/ca_client.py`
- Modify: `webapp/backend/app.py`

- [ ] **Step 1: Add streaming chat generator to ca_client.py**

Append to `webapp/backend/ca_client.py`:

```python
import json as _json


def chat_stream(conv_id, message_text):
    """Send a message and yield SSE-formatted event strings."""
    client = get_chat_client()

    message = geminidataanalytics.Message()
    message.user_message.text = message_text

    conv_ref = geminidataanalytics.ConversationReference()
    conv_ref.conversation = f"{PARENT}/conversations/{conv_id}"
    conv_ref.data_agent_context.data_agent = AGENT_RESOURCE

    request = geminidataanalytics.ChatRequest(
        parent=PARENT,
        messages=[message],
        conversation_reference=conv_ref,
    )

    has_content = False
    try:
        stream = client.chat(request=request, timeout=600)
        for response in stream:
            sm = response.system_message
            if not sm:
                continue

            if sm.text:
                text_type = sm.text.text_type
                if text_type == geminidataanalytics.TextMessage.TextType.THOUGHT:
                    summary = str(sm.text.parts[0]) if len(sm.text.parts) > 0 else ""
                    detail = str(sm.text.parts[1]) if len(sm.text.parts) > 1 else summary
                    yield _sse("thinking", {"summary": summary, "detail": detail})
                elif text_type == geminidataanalytics.TextMessage.TextType.FINAL_RESPONSE:
                    text = "\n".join(str(p) for p in sm.text.parts) if sm.text.parts else ""
                    if text.strip():
                        has_content = True
                        yield _sse("final", {"text": text})

            if sm.data:
                data_payload = {}
                if sm.data.generated_sql:
                    data_payload["generated_sql"] = sm.data.generated_sql
                if sm.data.result and sm.data.result.data:
                    fields = [f.name for f in sm.data.result.schema.fields]
                    rows = []
                    for row in sm.data.result.data:
                        row_dict = {}
                        for field in fields:
                            val = row.get(field)
                            row_dict[field] = str(val) if val is not None else None
                        rows.append(row_dict)
                    data_payload["result"] = {"fields": fields, "rows": rows}
                if data_payload:
                    has_content = True
                    yield _sse("data", data_payload)

            if sm.chart and sm.chart.result and sm.chart.result.vega_config:
                vega = _convert_proto_value(sm.chart.result.vega_config)
                has_content = True
                yield _sse("chart", {"vega_config": vega})

    except Exception as e:
        yield _sse("error", {"message": str(e)})

    if not has_content:
        yield _sse("error", {"message": "Agent didn't return results. Try asking again."})

    # Auto-set title from first message
    meta = _load_meta()
    if conv_id not in meta or meta[conv_id].get("title") == "New Chat":
        title = message_text[:50]
        meta.setdefault(conv_id, {})["title"] = title
        _save_meta(meta)

    yield _sse("done", {})


def _sse(event_type, data):
    return f"event: {event_type}\ndata: {_json.dumps(data, ensure_ascii=False)}\n\n"
```

- [ ] **Step 2: Add chat streaming route to app.py**

Add to `webapp/backend/app.py`:

```python
from fastapi.responses import StreamingResponse


class ChatRequest(BaseModel):
    message: str


@app.post("/api/conversations/{conv_id}/chat")
def chat(conv_id: str, body: ChatRequest):
    return StreamingResponse(
        ca_client.chat_stream(conv_id, body.message),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
```

- [ ] **Step 3: Test streaming chat**

Create a conversation and send a message:
```bash
# Create conversation
CONV_ID=$(curl -s -X POST http://localhost:8080/api/conversations | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")

# Send a chat message (streamed response)
curl -N -X POST http://localhost:8080/api/conversations/$CONV_ID/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "How many tables do you have access to?"}'
```

Expected: SSE events streaming back with `event: thinking`, `event: final`, and `event: done` lines.

- [ ] **Step 4: Commit**

```bash
git add webapp/backend/
git commit -m "feat(webapp): add streaming chat endpoint with SSE"
```

---

### Task 4: Implement schema endpoint

**Files:**
- Modify: `webapp/backend/ca_client.py`
- Modify: `webapp/backend/app.py`

- [ ] **Step 1: Add schema fetching to ca_client.py**

Append to `webapp/backend/ca_client.py`:

```python
_schema_cache = None


def get_schema():
    global _schema_cache
    if _schema_cache is not None:
        return _schema_cache

    agent_client = get_agent_client()
    agent = agent_client.get_data_agent(
        request=geminidataanalytics.GetDataAgentRequest(name=AGENT_RESOURCE)
    )

    table_refs = agent.data_analytics_agent.published_context.datasource_references.bq.table_references
    bq = get_bq_client()

    tables = []
    for ref in table_refs:
        table_id = f"{ref.project_id}.{ref.dataset_id}.{ref.table_id}"
        try:
            table = bq.get_table(table_id)
            columns = [
                {"name": field.name, "type": field.field_type}
                for field in table.schema
            ]
            tables.append({"name": ref.table_id, "columns": columns})
        except Exception:
            tables.append({"name": ref.table_id, "columns": []})

    _schema_cache = {"tables": tables}
    return _schema_cache
```

- [ ] **Step 2: Add schema route to app.py**

Add to `webapp/backend/app.py`:

```python
@app.get("/api/schema")
def get_schema():
    try:
        return ca_client.get_schema()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

- [ ] **Step 3: Test schema endpoint**

```bash
curl http://localhost:8080/api/schema | python3 -m json.tool
```

Expected: JSON with `tables` array, each containing `name` and `columns` with `name`/`type` pairs. Should list all 7 tables: `dim_quest_objective_info`, `dl2_ps_plus_players`, `dwd_dl2_player_active_d`, `dwm_dl2_full_register_and_active_d_nologinchannel`, `ods_dl2_igc_d`, `quests`, `session_created`.

- [ ] **Step 4: Commit**

```bash
git add webapp/backend/
git commit -m "feat(webapp): add schema endpoint with BQ table introspection"
```

---

### Task 5: Scaffold React frontend with Vite

**Files:**
- Create: `webapp/frontend/package.json`
- Create: `webapp/frontend/vite.config.js`
- Create: `webapp/frontend/index.html`
- Create: `webapp/frontend/src/main.jsx`
- Create: `webapp/frontend/src/App.jsx`
- Create: `webapp/frontend/src/App.css`

- [ ] **Step 1: Initialize frontend with Vite**

```bash
cd webapp/frontend
npm init -y
npm install react react-dom
npm install -D vite @vitejs/plugin-react
npm install vega-embed vega vega-lite
```

- [ ] **Step 2: Create vite.config.js**

Create `webapp/frontend/vite.config.js`:

```javascript
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api': 'http://localhost:8080',
    },
  },
  build: {
    outDir: '../static',
    emptyOutDir: true,
  },
})
```

- [ ] **Step 3: Create index.html**

Create `webapp/frontend/index.html`:

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>DL2 Analytics Chat</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet" />
</head>
<body>
  <div id="root"></div>
  <script type="module" src="/src/main.jsx"></script>
</body>
</html>
```

- [ ] **Step 4: Create main.jsx**

Create `webapp/frontend/src/main.jsx`:

```jsx
import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App'
import './App.css'

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
)
```

- [ ] **Step 5: Create App.css with dark theme**

Create `webapp/frontend/src/App.css`:

```css
:root {
  --bg: #0f172a;
  --card: #1e293b;
  --border: #334155;
  --text: #e2e8f0;
  --muted: #94a3b8;
  --accent: #3b82f6;
  --accent-hover: #2563eb;
  --user-bubble: #1d4ed8;
  --success: #22c55e;
  --error: #ef4444;
}

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  background: var(--bg);
  color: var(--text);
  font-family: 'Inter', -apple-system, system-ui, sans-serif;
  line-height: 1.6;
  height: 100vh;
  overflow: hidden;
}

#root {
  height: 100vh;
  display: flex;
}

.app-layout {
  display: flex;
  width: 100%;
  height: 100vh;
}

/* Sidebar */
.sidebar {
  width: 300px;
  min-width: 300px;
  background: var(--card);
  border-right: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  height: 100vh;
}

.sidebar-header {
  padding: 1rem;
  border-bottom: 1px solid var(--border);
}

.sidebar-header h2 {
  font-size: 1rem;
  margin-bottom: 0.5rem;
}

.new-chat-btn {
  width: 100%;
  padding: 0.5rem;
  background: var(--accent);
  color: #fff;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 0.85rem;
  font-weight: 500;
}

.new-chat-btn:hover {
  background: var(--accent-hover);
}

.conv-list {
  flex: 1;
  overflow-y: auto;
  padding: 0.5rem;
}

.conv-item {
  padding: 0.6rem 0.8rem;
  border-radius: 6px;
  cursor: pointer;
  font-size: 0.85rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.conv-item:hover {
  background: var(--border);
}

.conv-item.active {
  background: var(--accent);
}

.conv-title {
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.conv-title-input {
  flex: 1;
  background: var(--bg);
  border: 1px solid var(--accent);
  border-radius: 4px;
  color: var(--text);
  padding: 0.2rem 0.4rem;
  font-size: 0.85rem;
  outline: none;
}

.conv-rename-btn {
  background: none;
  border: none;
  color: var(--muted);
  cursor: pointer;
  padding: 0.2rem;
  font-size: 0.75rem;
  opacity: 0;
  transition: opacity 0.15s;
}

.conv-item:hover .conv-rename-btn {
  opacity: 1;
}

.conv-time {
  font-size: 0.7rem;
  color: var(--muted);
  margin-left: 0.5rem;
  white-space: nowrap;
}

/* Schema tree */
.schema-section {
  border-top: 1px solid var(--border);
  padding: 0.5rem;
  overflow-y: auto;
  max-height: 40vh;
}

.schema-section h3 {
  font-size: 0.8rem;
  color: var(--muted);
  text-transform: uppercase;
  letter-spacing: 0.05em;
  padding: 0.5rem;
  cursor: pointer;
  user-select: none;
}

.schema-table {
  padding: 0.3rem 0.5rem;
}

.schema-table-name {
  font-size: 0.8rem;
  font-weight: 500;
  cursor: pointer;
  padding: 0.3rem 0.5rem;
  border-radius: 4px;
  user-select: none;
}

.schema-table-name:hover {
  background: var(--border);
}

.schema-columns {
  padding-left: 1.5rem;
  font-size: 0.75rem;
}

.schema-col {
  display: flex;
  justify-content: space-between;
  padding: 0.15rem 0.5rem;
  color: var(--muted);
}

.schema-col-type {
  color: var(--accent);
  font-size: 0.7rem;
}

/* Chat area */
.chat-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  height: 100vh;
}

.chat-header {
  padding: 0.8rem 1.5rem;
  border-bottom: 1px solid var(--border);
  font-weight: 600;
  font-size: 1rem;
}

.messages-container {
  flex: 1;
  overflow-y: auto;
  padding: 1rem 1.5rem;
}

/* Messages */
.message {
  margin-bottom: 1rem;
  max-width: 85%;
}

.message.user {
  margin-left: auto;
}

.message.agent {
  margin-right: auto;
}

.user-bubble {
  background: var(--user-bubble);
  padding: 0.6rem 1rem;
  border-radius: 12px 12px 2px 12px;
  font-size: 0.9rem;
}

.agent-block {
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: 8px;
  overflow: hidden;
}

/* Thinking block */
.thinking-header {
  padding: 0.6rem 1rem;
  cursor: pointer;
  font-size: 0.85rem;
  color: var(--muted);
  display: flex;
  align-items: center;
  gap: 0.5rem;
  border-bottom: 1px solid var(--border);
  user-select: none;
}

.thinking-header:hover {
  background: rgba(59, 130, 246, 0.08);
}

.thinking-arrow {
  transition: transform 0.2s;
  font-size: 0.7rem;
}

.thinking-arrow.expanded {
  transform: rotate(90deg);
}

.thinking-detail {
  padding: 0.8rem 1rem;
  font-size: 0.8rem;
  color: var(--muted);
  background: var(--bg);
  white-space: pre-wrap;
  max-height: 300px;
  overflow-y: auto;
}

.fun-status {
  padding: 0.4rem 1rem;
  font-size: 0.8rem;
  color: var(--accent);
  font-style: italic;
}

/* SQL block */
.sql-block {
  padding: 0.8rem 1rem;
  border-bottom: 1px solid var(--border);
}

.sql-block pre {
  background: var(--bg);
  border-radius: 6px;
  padding: 0.6rem;
  font-size: 0.78rem;
  overflow-x: auto;
  white-space: pre-wrap;
  word-break: break-word;
}

/* Data table */
.data-table-container {
  max-height: 400px;
  overflow: auto;
  border-bottom: 1px solid var(--border);
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.78rem;
}

.data-table th {
  background: var(--bg);
  padding: 0.4rem 0.6rem;
  text-align: left;
  font-size: 0.75rem;
  color: var(--muted);
  text-transform: uppercase;
  position: sticky;
  top: 0;
}

.data-table td {
  padding: 0.3rem 0.6rem;
  border-top: 1px solid var(--border);
  white-space: nowrap;
}

/* Chart block */
.chart-container {
  padding: 1rem;
  border-bottom: 1px solid var(--border);
}

/* Final text */
.final-text {
  padding: 0.8rem 1rem;
  font-size: 0.9rem;
  white-space: pre-wrap;
}

/* Error in message */
.message-error {
  padding: 0.8rem 1rem;
  color: var(--error);
  font-size: 0.85rem;
}

.retry-btn {
  margin-top: 0.5rem;
  padding: 0.3rem 0.8rem;
  background: var(--border);
  color: var(--text);
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.8rem;
}

.retry-btn:hover {
  background: var(--muted);
  color: var(--bg);
}

/* Input bar */
.input-bar {
  padding: 1rem 1.5rem;
  border-top: 1px solid var(--border);
  display: flex;
  gap: 0.5rem;
}

.input-bar input {
  flex: 1;
  padding: 0.6rem 1rem;
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: 8px;
  color: var(--text);
  font-size: 0.9rem;
  outline: none;
}

.input-bar input:focus {
  border-color: var(--accent);
}

.input-bar input:disabled {
  opacity: 0.5;
}

.send-btn {
  padding: 0.6rem 1.2rem;
  background: var(--accent);
  color: #fff;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 500;
  font-size: 0.9rem;
}

.send-btn:hover {
  background: var(--accent-hover);
}

.send-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* Sample questions */
.sample-questions {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  gap: 1rem;
  padding: 2rem;
}

.sample-questions h2 {
  color: var(--muted);
  font-size: 1.2rem;
  margin-bottom: 1rem;
}

.sample-card {
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 1rem 1.5rem;
  cursor: pointer;
  font-size: 0.9rem;
  max-width: 500px;
  width: 100%;
  transition: border-color 0.15s;
}

.sample-card:hover {
  border-color: var(--accent);
}
```

- [ ] **Step 6: Create placeholder App.jsx**

Create `webapp/frontend/src/App.jsx`:

```jsx
import React from 'react'

export default function App() {
  return (
    <div className="app-layout">
      <aside className="sidebar">
        <div className="sidebar-header">
          <h2>DL2 Analytics</h2>
          <button className="new-chat-btn">+ New Chat</button>
        </div>
        <div className="conv-list">
          <p style={{ color: 'var(--muted)', padding: '1rem', fontSize: '0.85rem' }}>
            Loading conversations...
          </p>
        </div>
      </aside>
      <main className="chat-area">
        <div className="chat-header">New Chat</div>
        <div className="messages-container">
          <p style={{ color: 'var(--muted)', textAlign: 'center', marginTop: '2rem' }}>
            Chat UI coming soon
          </p>
        </div>
        <div className="input-bar">
          <input placeholder="Ask a question..." disabled />
          <button className="send-btn" disabled>Send</button>
        </div>
      </main>
    </div>
  )
}
```

- [ ] **Step 7: Verify frontend dev server**

```bash
cd webapp/frontend && npm run dev
```

Open `http://localhost:5173` (or use SSH port forwarding). Should show the dark-themed two-panel layout with sidebar and chat area placeholder.

- [ ] **Step 8: Commit**

```bash
git add webapp/frontend/
git commit -m "feat(webapp): scaffold React frontend with Vite and dark theme"
```

---

### Task 6: Build Sidebar component with conversations and schema

**Files:**
- Create: `webapp/frontend/src/components/Sidebar.jsx`
- Create: `webapp/frontend/src/components/SchemaTree.jsx`
- Modify: `webapp/frontend/src/App.jsx`

- [ ] **Step 1: Create SchemaTree.jsx**

Create `webapp/frontend/src/components/SchemaTree.jsx`:

```jsx
import React, { useState, useEffect } from 'react'

export default function SchemaTree() {
  const [schema, setSchema] = useState(null)
  const [expanded, setExpanded] = useState({})
  const [visible, setVisible] = useState(true)

  useEffect(() => {
    fetch('/api/schema')
      .then(r => r.json())
      .then(setSchema)
      .catch(() => setSchema({ tables: [] }))
  }, [])

  const toggle = (name) => {
    setExpanded(prev => ({ ...prev, [name]: !prev[name] }))
  }

  return (
    <div className="schema-section">
      <h3 onClick={() => setVisible(!visible)}>
        {visible ? '▾' : '▸'} Tables
      </h3>
      {visible && schema && schema.tables.map(table => (
        <div className="schema-table" key={table.name}>
          <div className="schema-table-name" onClick={() => toggle(table.name)}>
            {expanded[table.name] ? '▾' : '▸'} {table.name}
          </div>
          {expanded[table.name] && (
            <div className="schema-columns">
              {table.columns.map(col => (
                <div className="schema-col" key={col.name}>
                  <span>{col.name}</span>
                  <span className="schema-col-type">{col.type}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      ))}
      {visible && !schema && (
        <p style={{ color: 'var(--muted)', padding: '0.5rem', fontSize: '0.8rem' }}>
          Loading schema...
        </p>
      )}
    </div>
  )
}
```

- [ ] **Step 2: Create Sidebar.jsx**

Create `webapp/frontend/src/components/Sidebar.jsx`:

```jsx
import React, { useState } from 'react'
import SchemaTree from './SchemaTree'

export default function Sidebar({ conversations, activeId, onSelect, onCreate, onRename }) {
  const [editingId, setEditingId] = useState(null)
  const [editValue, setEditValue] = useState('')

  const startRename = (e, conv) => {
    e.stopPropagation()
    setEditingId(conv.id)
    setEditValue(conv.title)
  }

  const submitRename = (convId) => {
    if (editValue.trim()) {
      onRename(convId, editValue.trim())
    }
    setEditingId(null)
  }

  const handleKeyDown = (e, convId) => {
    if (e.key === 'Enter') submitRename(convId)
    if (e.key === 'Escape') setEditingId(null)
  }

  const formatTime = (isoStr) => {
    if (!isoStr) return ''
    const d = new Date(isoStr)
    const now = new Date()
    if (d.toDateString() === now.toDateString()) {
      return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    }
    return d.toLocaleDateString([], { month: 'short', day: 'numeric' })
  }

  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <h2>DL2 Analytics</h2>
        <button className="new-chat-btn" onClick={onCreate}>+ New Chat</button>
      </div>
      <div className="conv-list">
        {conversations.map(conv => (
          <div
            key={conv.id}
            className={`conv-item ${conv.id === activeId ? 'active' : ''}`}
            onClick={() => onSelect(conv.id)}
          >
            {editingId === conv.id ? (
              <input
                className="conv-title-input"
                value={editValue}
                onChange={e => setEditValue(e.target.value)}
                onBlur={() => submitRename(conv.id)}
                onKeyDown={e => handleKeyDown(e, conv.id)}
                autoFocus
                onClick={e => e.stopPropagation()}
              />
            ) : (
              <>
                <span className="conv-title">{conv.title}</span>
                <button className="conv-rename-btn" onClick={e => startRename(e, conv)}>
                  ✏
                </button>
                <span className="conv-time">
                  {formatTime(conv.last_used_time || conv.create_time)}
                </span>
              </>
            )}
          </div>
        ))}
        {conversations.length === 0 && (
          <p style={{ color: 'var(--muted)', padding: '1rem', fontSize: '0.85rem' }}>
            No conversations yet
          </p>
        )}
      </div>
      <SchemaTree />
    </aside>
  )
}
```

- [ ] **Step 3: Update App.jsx to use Sidebar with state**

Replace `webapp/frontend/src/App.jsx`:

```jsx
import React, { useState, useEffect, useCallback } from 'react'
import Sidebar from './components/Sidebar'

export default function App() {
  const [conversations, setConversations] = useState([])
  const [activeConvId, setActiveConvId] = useState(null)

  const loadConversations = useCallback(() => {
    fetch('/api/conversations')
      .then(r => r.json())
      .then(data => {
        setConversations(data)
        if (!activeConvId && data.length > 0) {
          setActiveConvId(data[0].id)
        }
      })
      .catch(console.error)
  }, [activeConvId])

  useEffect(() => { loadConversations() }, [])

  const handleCreate = () => {
    fetch('/api/conversations', { method: 'POST' })
      .then(r => r.json())
      .then(conv => {
        setActiveConvId(conv.id)
        loadConversations()
      })
      .catch(console.error)
  }

  const handleRename = (convId, title) => {
    fetch(`/api/conversations/${convId}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title }),
    })
      .then(() => loadConversations())
      .catch(console.error)
  }

  return (
    <div className="app-layout">
      <Sidebar
        conversations={conversations}
        activeId={activeConvId}
        onSelect={setActiveConvId}
        onCreate={handleCreate}
        onRename={handleRename}
      />
      <main className="chat-area">
        <div className="chat-header">
          {conversations.find(c => c.id === activeConvId)?.title || 'New Chat'}
        </div>
        <div className="messages-container">
          <p style={{ color: 'var(--muted)', textAlign: 'center', marginTop: '2rem' }}>
            Select a conversation or start a new chat
          </p>
        </div>
        <div className="input-bar">
          <input placeholder="Ask a question..." disabled />
          <button className="send-btn" disabled>Send</button>
        </div>
      </main>
    </div>
  )
}
```

- [ ] **Step 4: Verify sidebar functionality**

Start both backend and frontend dev servers:
```bash
# Terminal 1 — backend
cd webapp && uvicorn backend.app:app --host 0.0.0.0 --port 8080

# Terminal 2 — frontend (proxies /api to :8080)
cd webapp/frontend && npm run dev
```

Open the app. Verify:
- Schema tree loads and tables are expandable
- "New Chat" creates a conversation that appears in the list
- Clicking the pencil icon enables inline rename
- Active conversation is highlighted

- [ ] **Step 5: Commit**

```bash
git add webapp/frontend/src/
git commit -m "feat(webapp): add Sidebar with conversation list and schema browser"
```

---

### Task 7: Build SampleQuestions component

**Files:**
- Create: `webapp/frontend/src/components/SampleQuestions.jsx`

- [ ] **Step 1: Create SampleQuestions.jsx**

Create `webapp/frontend/src/components/SampleQuestions.jsx`:

```jsx
import React from 'react'

const QUESTIONS = [
  'What questions may I ask?',
  'What is the daily active user count by platform for the last 30 days?',
  'Show me the monthly pay rate and ARPPU across all platforms',
]

export default function SampleQuestions({ onSelect }) {
  return (
    <div className="sample-questions">
      <h2>Start a conversation</h2>
      {QUESTIONS.map((q, i) => (
        <div key={i} className="sample-card" onClick={() => onSelect(q)}>
          {q}
        </div>
      ))}
    </div>
  )
}
```

- [ ] **Step 2: Commit**

```bash
git add webapp/frontend/src/components/SampleQuestions.jsx
git commit -m "feat(webapp): add SampleQuestions component"
```

---

### Task 8: Build message sub-components (ThinkingBlock, DataTable, ChartBlock)

**Files:**
- Create: `webapp/frontend/src/components/ThinkingBlock.jsx`
- Create: `webapp/frontend/src/components/DataTable.jsx`
- Create: `webapp/frontend/src/components/ChartBlock.jsx`

- [ ] **Step 1: Create ThinkingBlock.jsx**

Create `webapp/frontend/src/components/ThinkingBlock.jsx`:

```jsx
import React, { useState, useEffect } from 'react'

const FUN_MESSAGES = [
  'Crunching numbers at the speed of light...',
  'Asking BigQuery nicely...',
  'Counting all the zombies...',
  'Bribing the database with cookies...',
  'Teaching SQL to a parrot...',
  'Rolling a D20 for query optimization...',
  'Summoning the data spirits...',
  'Negotiating with the data warehouse...',
  'Polishing the query crystals...',
  'Herding data into neat little rows...',
]

export default function ThinkingBlock({ summary, detail, isStreaming }) {
  const [expanded, setExpanded] = useState(false)
  const [funIndex, setFunIndex] = useState(() => Math.floor(Math.random() * FUN_MESSAGES.length))

  useEffect(() => {
    if (!isStreaming) return
    const interval = setInterval(() => {
      setFunIndex(prev => (prev + 1) % FUN_MESSAGES.length)
    }, 2500)
    return () => clearInterval(interval)
  }, [isStreaming])

  return (
    <div>
      <div className="thinking-header" onClick={() => setExpanded(!expanded)}>
        <span className={`thinking-arrow ${expanded ? 'expanded' : ''}`}>▶</span>
        <span>Thinking...</span>
        {summary && <span style={{ marginLeft: '0.5rem', fontSize: '0.8rem' }}>{summary}</span>}
      </div>
      {isStreaming && !expanded && (
        <div className="fun-status">
          {'🤔 '}{FUN_MESSAGES[funIndex]}
        </div>
      )}
      {expanded && detail && (
        <div className="thinking-detail">{detail}</div>
      )}
    </div>
  )
}
```

- [ ] **Step 2: Create DataTable.jsx**

Create `webapp/frontend/src/components/DataTable.jsx`:

```jsx
import React from 'react'

export default function DataTable({ fields, rows }) {
  if (!fields || !rows || rows.length === 0) return null

  return (
    <div className="data-table-container">
      <table className="data-table">
        <thead>
          <tr>
            {fields.map(f => <th key={f}>{f}</th>)}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, i) => (
            <tr key={i}>
              {fields.map(f => <td key={f}>{row[f] ?? ''}</td>)}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
```

- [ ] **Step 3: Create ChartBlock.jsx**

Create `webapp/frontend/src/components/ChartBlock.jsx`:

```jsx
import React, { useRef, useEffect } from 'react'
import vegaEmbed from 'vega-embed'

export default function ChartBlock({ vegaConfig }) {
  const containerRef = useRef(null)

  useEffect(() => {
    if (!containerRef.current || !vegaConfig) return

    const spec = {
      ...vegaConfig,
      background: '#1e293b',
      config: {
        ...vegaConfig.config,
        axis: {
          labelColor: '#94a3b8',
          titleColor: '#e2e8f0',
          gridColor: '#334155',
          domainColor: '#334155',
          tickColor: '#334155',
          ...(vegaConfig.config?.axis || {}),
        },
        legend: {
          labelColor: '#94a3b8',
          titleColor: '#e2e8f0',
          ...(vegaConfig.config?.legend || {}),
        },
        title: {
          color: '#e2e8f0',
          ...(vegaConfig.config?.title || {}),
        },
        view: {
          stroke: '#334155',
          ...(vegaConfig.config?.view || {}),
        },
      },
    }

    vegaEmbed(containerRef.current, spec, {
      actions: false,
      theme: 'dark',
    }).catch(console.error)
  }, [vegaConfig])

  return <div className="chart-container" ref={containerRef} />
}
```

- [ ] **Step 4: Commit**

```bash
git add webapp/frontend/src/components/ThinkingBlock.jsx \
        webapp/frontend/src/components/DataTable.jsx \
        webapp/frontend/src/components/ChartBlock.jsx
git commit -m "feat(webapp): add ThinkingBlock, DataTable, and ChartBlock components"
```

---

### Task 9: Build Message component

**Files:**
- Create: `webapp/frontend/src/components/Message.jsx`

- [ ] **Step 1: Create Message.jsx**

Create `webapp/frontend/src/components/Message.jsx`:

```jsx
import React from 'react'
import ThinkingBlock from './ThinkingBlock'
import DataTable from './DataTable'
import ChartBlock from './ChartBlock'

export default function Message({ message, isStreaming }) {
  if (message.role === 'user') {
    return (
      <div className="message user">
        <div className="user-bubble">{message.text}</div>
      </div>
    )
  }

  const parts = message.parts || []
  const hasContent = parts.some(p => p.type === 'data' || p.type === 'chart' || p.type === 'final')
  const hasError = parts.some(p => p.type === 'error')

  return (
    <div className="message agent">
      <div className="agent-block">
        {parts.map((part, i) => {
          switch (part.type) {
            case 'thinking':
              return (
                <ThinkingBlock
                  key={i}
                  summary={part.summary}
                  detail={part.detail}
                  isStreaming={isStreaming && !hasContent}
                />
              )
            case 'data':
              return (
                <React.Fragment key={i}>
                  {part.generated_sql && (
                    <div className="sql-block">
                      <pre><code>{part.generated_sql}</code></pre>
                    </div>
                  )}
                  {part.result && (
                    <DataTable fields={part.result.fields} rows={part.result.rows} />
                  )}
                </React.Fragment>
              )
            case 'chart':
              return <ChartBlock key={i} vegaConfig={part.vega_config} />
            case 'final':
              return <div key={i} className="final-text">{part.text}</div>
            case 'error':
              return (
                <div key={i} className="message-error">
                  {part.message}
                  {message.onRetry && (
                    <button className="retry-btn" onClick={message.onRetry}>Retry</button>
                  )}
                </div>
              )
            default:
              return null
          }
        })}
        {isStreaming && parts.length === 0 && (
          <div className="fun-status">{'🤔 '}Waking up the agent...</div>
        )}
      </div>
    </div>
  )
}
```

- [ ] **Step 2: Commit**

```bash
git add webapp/frontend/src/components/Message.jsx
git commit -m "feat(webapp): add Message component assembling sub-components"
```

---

### Task 10: Build ChatWindow with SSE streaming

**Files:**
- Create: `webapp/frontend/src/components/ChatWindow.jsx`

- [ ] **Step 1: Create ChatWindow.jsx**

Create `webapp/frontend/src/components/ChatWindow.jsx`:

```jsx
import React, { useState, useEffect, useRef, useCallback } from 'react'
import Message from './Message'
import SampleQuestions from './SampleQuestions'

export default function ChatWindow({ convId, convTitle, onTitleUpdate }) {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [streaming, setStreaming] = useState(false)
  const [loaded, setLoaded] = useState(false)
  const messagesEndRef = useRef(null)
  const abortRef = useRef(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(scrollToBottom, [messages, streaming])

  useEffect(() => {
    if (!convId) { setMessages([]); setLoaded(false); return }
    setLoaded(false)
    fetch(`/api/conversations/${convId}/messages`)
      .then(r => r.json())
      .then(data => {
        const mapped = data
          .filter(m => m.role && (m.text || (m.parts && m.parts.length > 0)))
          .map(m => ({
            role: m.role,
            text: m.text || '',
            parts: m.parts || [],
          }))
        setMessages(mapped)
        setLoaded(true)
      })
      .catch(() => setLoaded(true))
  }, [convId])

  const sendMessage = useCallback(async (text) => {
    if (!text.trim() || !convId || streaming) return
    const userMsg = { role: 'user', text: text.trim() }
    const agentMsg = { role: 'agent', parts: [] }

    setMessages(prev => [...prev, userMsg, agentMsg])
    setInput('')
    setStreaming(true)

    const controller = new AbortController()
    abortRef.current = controller

    try {
      const resp = await fetch(`/api/conversations/${convId}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: text.trim() }),
        signal: controller.signal,
      })

      const reader = resp.body.getReader()
      const decoder = new TextDecoder()
      let buffer = ''

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop()

        let eventType = null
        for (const line of lines) {
          if (line.startsWith('event: ')) {
            eventType = line.slice(7).trim()
          } else if (line.startsWith('data: ') && eventType) {
            try {
              const data = JSON.parse(line.slice(6))
              setMessages(prev => {
                const updated = [...prev]
                const last = { ...updated[updated.length - 1] }
                last.parts = [...last.parts, { type: eventType, ...data }]
                updated[updated.length - 1] = last
                return updated
              })
            } catch {}
            eventType = null
          }
        }
      }
    } catch (err) {
      if (err.name !== 'AbortError') {
        setMessages(prev => {
          const updated = [...prev]
          const last = { ...updated[updated.length - 1] }
          last.parts = [...last.parts, { type: 'error', message: 'Connection failed. Try again.' }]
          updated[updated.length - 1] = last
          return updated
        })
      }
    }

    setStreaming(false)
    if (onTitleUpdate) onTitleUpdate()
  }, [convId, streaming, onTitleUpdate])

  const handleRetry = useCallback((msgIndex) => {
    const userMsgIndex = msgIndex - 1
    if (userMsgIndex >= 0 && messages[userMsgIndex]?.role === 'user') {
      setMessages(prev => prev.slice(0, userMsgIndex))
      sendMessage(messages[userMsgIndex].text)
    }
  }, [messages, sendMessage])

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage(input)
    }
  }

  const showSamples = loaded && messages.length === 0 && !streaming

  return (
    <main className="chat-area">
      <div className="chat-header">{convTitle || 'New Chat'}</div>
      <div className="messages-container">
        {showSamples && <SampleQuestions onSelect={sendMessage} />}
        {messages.map((msg, i) => (
          <Message
            key={i}
            message={{
              ...msg,
              onRetry: msg.role === 'agent' ? () => handleRetry(i) : undefined,
            }}
            isStreaming={streaming && i === messages.length - 1 && msg.role === 'agent'}
          />
        ))}
        <div ref={messagesEndRef} />
      </div>
      <div className="input-bar">
        <input
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask a question..."
          disabled={streaming || !convId}
        />
        <button
          className="send-btn"
          onClick={() => sendMessage(input)}
          disabled={streaming || !input.trim() || !convId}
        >
          Send
        </button>
      </div>
    </main>
  )
}
```

- [ ] **Step 2: Commit**

```bash
git add webapp/frontend/src/components/ChatWindow.jsx
git commit -m "feat(webapp): add ChatWindow with SSE streaming and retry"
```

---

### Task 11: Wire up App.jsx with ChatWindow

**Files:**
- Modify: `webapp/frontend/src/App.jsx`

- [ ] **Step 1: Update App.jsx to integrate ChatWindow**

Replace `webapp/frontend/src/App.jsx`:

```jsx
import React, { useState, useEffect, useCallback } from 'react'
import Sidebar from './components/Sidebar'
import ChatWindow from './components/ChatWindow'

export default function App() {
  const [conversations, setConversations] = useState([])
  const [activeConvId, setActiveConvId] = useState(null)

  const loadConversations = useCallback(() => {
    return fetch('/api/conversations')
      .then(r => r.json())
      .then(data => {
        setConversations(data)
        return data
      })
      .catch(err => { console.error(err); return [] })
  }, [])

  useEffect(() => {
    loadConversations().then(data => {
      if (data.length > 0) {
        setActiveConvId(data[0].id)
      }
    })
  }, [])

  const handleCreate = () => {
    fetch('/api/conversations', { method: 'POST' })
      .then(r => r.json())
      .then(conv => {
        setActiveConvId(conv.id)
        loadConversations()
      })
      .catch(console.error)
  }

  const handleRename = (convId, title) => {
    fetch(`/api/conversations/${convId}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title }),
    })
      .then(() => loadConversations())
      .catch(console.error)
  }

  const activeConv = conversations.find(c => c.id === activeConvId)

  return (
    <div className="app-layout">
      <Sidebar
        conversations={conversations}
        activeId={activeConvId}
        onSelect={setActiveConvId}
        onCreate={handleCreate}
        onRename={handleRename}
      />
      <ChatWindow
        convId={activeConvId}
        convTitle={activeConv?.title}
        onTitleUpdate={loadConversations}
      />
    </div>
  )
}
```

- [ ] **Step 2: End-to-end test**

Start both servers:
```bash
# Terminal 1
cd webapp && uvicorn backend.app:app --host 0.0.0.0 --port 8080

# Terminal 2
cd webapp/frontend && npm run dev
```

Test the full flow:
1. App loads → sidebar shows conversation list (may be empty) + schema tree
2. Click "New Chat" → new conversation created, sample questions appear
3. Click a sample question → message sends, SSE stream renders:
   - ThinkingBlock appears with rotating fun messages
   - SQL block appears when data arrives
   - DataTable renders result rows
   - Chart renders if agent returns one
   - Final text appears
4. Type a follow-up question → multi-turn works (conversation context preserved)
5. Rename conversation via pencil icon → title updates in sidebar

- [ ] **Step 3: Commit**

```bash
git add webapp/frontend/src/App.jsx
git commit -m "feat(webapp): wire up App with ChatWindow for full chat flow"
```

---

### Task 12: Dockerfile and deploy script

**Files:**
- Create: `webapp/Dockerfile`
- Create: `webapp/deploy.sh`

- [ ] **Step 1: Create multi-stage Dockerfile**

Create `webapp/Dockerfile`:

```dockerfile
FROM node:22-slim AS frontend-build
WORKDIR /build/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ .
RUN npm run build

FROM python:3.13-slim
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ ./backend/
COPY --from=frontend-build /build/static ./static/
ENV PORT=8080
CMD ["uvicorn", "backend.app:app", "--host", "0.0.0.0", "--port", "8080"]
```

- [ ] **Step 2: Create deploy.sh**

Create `webapp/deploy.sh`:

```bash
#!/bin/bash
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ID="lufeng-demo"
REGION="us-central1"
SERVICE_NAME="dl2-chat-app"

cd "$SCRIPT_DIR"

echo ">>> Deploying to Cloud Run ($SERVICE_NAME in $PROJECT_ID / $REGION)..."

gcloud run deploy "$SERVICE_NAME" \
  --project="$PROJECT_ID" \
  --region="$REGION" \
  --source="$SCRIPT_DIR" \
  --port=8080 \
  --allow-unauthenticated \
  --memory=512Mi \
  --cpu=1 \
  --min-instances=0 \
  --max-instances=2 \
  --timeout=600 \
  --quiet

URL=$(gcloud run services describe "$SERVICE_NAME" \
  --project="$PROJECT_ID" \
  --region="$REGION" \
  --format="value(status.url)")

echo ""
echo "Chat app deployed successfully!"
echo "URL: $URL"
```

- [ ] **Step 3: Update app.py static file path for Docker context**

The Dockerfile copies the built frontend to `/app/static/`. Update the static mount in `webapp/backend/app.py` to handle both dev and production paths:

```python
STATIC_DIR = os.path.join(os.path.dirname(__file__), "..", "static")
if os.path.isdir(STATIC_DIR):
    app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
```

This is already correct from Task 1. The path `../static` from `backend/app.py` resolves to `webapp/static/` (the Vite build output target in `vite.config.js`).

- [ ] **Step 4: Test Docker build locally**

```bash
cd webapp
docker build -t dl2-chat-app .
docker run -p 8080:8080 \
  -v "$HOME/.config/gcloud:/root/.config/gcloud:ro" \
  -e GOOGLE_CLOUD_PROJECT=lufeng-demo \
  dl2-chat-app
```

Open `http://localhost:8080` — should serve the full app (React frontend + API).

- [ ] **Step 5: Deploy to Cloud Run**

```bash
bash webapp/deploy.sh
```

Expected: Successful deploy, prints the Cloud Run URL.

- [ ] **Step 6: Commit**

```bash
git add webapp/Dockerfile webapp/deploy.sh
git commit -m "feat(webapp): add Dockerfile and Cloud Run deploy script"
```

---

### Task 13: Add .gitignore and final cleanup

**Files:**
- Create: `webapp/.gitignore`
- Create: `webapp/frontend/.gitignore`

- [ ] **Step 1: Create webapp/.gitignore**

Create `webapp/.gitignore`:

```
__pycache__/
*.pyc
static/
.superpowers/
```

- [ ] **Step 2: Create webapp/frontend/.gitignore**

Create `webapp/frontend/.gitignore`:

```
node_modules/
dist/
```

- [ ] **Step 3: Commit**

```bash
git add webapp/.gitignore webapp/frontend/.gitignore
git commit -m "chore(webapp): add gitignore files"
```
