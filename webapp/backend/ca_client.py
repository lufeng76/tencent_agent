import html
import json
import os

from google.cloud import geminidataanalytics
from google.cloud import bigquery
from google.cloud import storage

PROJECT = "lufeng-demo"
LOCATION = "global"
AGENT_ID = "agent_24cb3d6b-4eab-4b1c-9895-1a0b8fb9cd30"
AGENT_RESOURCE = f"projects/{PROJECT}/locations/{LOCATION}/dataAgents/{AGENT_ID}"
PARENT = f"projects/{PROJECT}/locations/{LOCATION}"

GCS_BUCKET = "lufeng-demo"
GCS_META_BLOB = "dl2-chat-app/conversations_meta.json"

_chat_client = None
_agent_client = None
_bq_client = None
_gcs_client = None
_schema_cache = None
_meta_cache = None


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


def _get_gcs_client():
    global _gcs_client
    if _gcs_client is None:
        _gcs_client = storage.Client(project=PROJECT)
    return _gcs_client


def _load_meta():
    global _meta_cache
    if _meta_cache is not None:
        return _meta_cache
    try:
        bucket = _get_gcs_client().bucket(GCS_BUCKET)
        blob = bucket.blob(GCS_META_BLOB)
        data = blob.download_as_text()
        _meta_cache = json.loads(data)
    except Exception:
        _meta_cache = {}
    return _meta_cache


def _save_meta(meta):
    global _meta_cache
    _meta_cache = meta
    bucket = _get_gcs_client().bucket(GCS_BUCKET)
    blob = bucket.blob(GCS_META_BLOB)
    blob.upload_from_string(json.dumps(meta, indent=2), content_type="application/json")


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
    global _meta_cache
    _meta_cache = None
    client = get_chat_client()
    request = geminidataanalytics.ListConversationsRequest(
        parent=PARENT,
        page_size=100,
    )
    meta = _load_meta()
    results = []
    for conv in client.list_conversations(request=request):
        if AGENT_RESOURCE not in conv.agents:
            continue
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


def delete_conversation(conv_id):
    client = get_chat_client()
    conv_name = f"{PARENT}/conversations/{conv_id}"
    request = geminidataanalytics.DeleteConversationRequest(name=conv_name)
    client.delete_conversation(request=request)
    meta = _load_meta()
    meta.pop(conv_id, None)
    _save_meta(meta)


def list_messages(conv_id):
    client = get_chat_client()
    conv_name = f"{PARENT}/conversations/{conv_id}"
    request = geminidataanalytics.ListMessagesRequest(parent=conv_name)

    raw = []
    for storage_msg in client.list_messages(request=request):
        msg = storage_msg.message
        if msg.user_message and msg.user_message.text:
            raw.append({"role": "user", "text": msg.user_message.text})
        elif msg.system_message:
            parts = _parse_system_message(msg.system_message)
            if parts:
                raw.append({"role": "agent", "parts": parts})

    raw.reverse()

    grouped = []
    for entry in raw:
        if entry["role"] == "user":
            grouped.append(entry)
        else:
            if grouped and grouped[-1].get("role") == "agent":
                grouped[-1]["parts"].extend(entry["parts"])
            else:
                grouped.append(entry)

    for entry in grouped:
        if entry.get("role") != "agent":
            continue
        seen_sql = set()
        merged_followup = None
        deduped = []
        for part in entry["parts"]:
            if part.get("type") == "data" and part.get("generated_sql"):
                sql = part["generated_sql"]
                if sql in seen_sql:
                    continue
                seen_sql.add(sql)
            if part.get("type") == "followup":
                if merged_followup is None:
                    merged_followup = part
                    deduped.append(part)
                else:
                    merged_followup["questions"].extend(part["questions"])
                continue
            deduped.append(part)
        entry["parts"] = deduped

    return grouped


def _parse_system_message(sm):
    parts = []
    if sm.text:
        text_type = sm.text.text_type
        if text_type == geminidataanalytics.TextMessage.TextType.THOUGHT:
            summary = str(sm.text.parts[0]) if len(sm.text.parts) > 0 else ""
            detail = str(sm.text.parts[1]) if len(sm.text.parts) > 1 else summary
            parts.append({"type": "thinking", "summary": summary, "detail": detail})
        elif text_type == geminidataanalytics.TextMessage.TextType.FINAL_RESPONSE:
            text_content = "\n".join(str(p) for p in sm.text.parts) if sm.text.parts else ""
            parts.append({"type": "final", "text": text_content})
        elif text_type == geminidataanalytics.TextMessage.TextType.TEXT_TYPE_UNSPECIFIED:
            questions = [html.unescape(str(p).strip()) for p in sm.text.parts if str(p).strip()]
            if questions:
                parts.append({"type": "followup", "questions": questions})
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


def chat_stream(conv_id, message_text):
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
    seen_sql = set()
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
                elif text_type == geminidataanalytics.TextMessage.TextType.TEXT_TYPE_UNSPECIFIED:
                    questions = [html.unescape(str(p).strip()) for p in sm.text.parts if str(p).strip()]
                    if questions:
                        has_content = True
                        yield _sse("followup", {"questions": questions})

            if sm.data:
                data_payload = {}
                if sm.data.generated_sql:
                    sql = sm.data.generated_sql
                    if sql not in seen_sql:
                        data_payload["generated_sql"] = sql
                        seen_sql.add(sql)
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

    meta = _load_meta()
    if conv_id not in meta or meta[conv_id].get("title") == "New Chat":
        title = message_text[:50]
        meta.setdefault(conv_id, {})["title"] = title
        _save_meta(meta)

    yield _sse("done", {})


def _sse(event_type, data):
    return f"event: {event_type}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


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
            tables.append({
                "name": ref.table_id,
                "description": table.description or "",
            })
        except Exception:
            tables.append({"name": ref.table_id, "description": ""})

    _schema_cache = {"tables": tables}
    return _schema_cache
