import os
import re

from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from webapp.backend import ca_client

app = FastAPI(title="DL2 CA Chat")

_CONV_ID_RE = re.compile(r"^[a-zA-Z0-9_-]+$")


def _validate_conv_id(conv_id: str) -> str:
    if not _CONV_ID_RE.match(conv_id):
        raise HTTPException(status_code=400, detail="Invalid conversation ID")
    return conv_id


class RenameRequest(BaseModel):
    title: str


class ChatRequest(BaseModel):
    message: str


@app.get("/api/health")
def health():
    return {"status": "ok"}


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
    _validate_conv_id(conv_id)
    return ca_client.rename_conversation(conv_id, body.title)


@app.delete("/api/conversations/{conv_id}")
def delete_conversation(conv_id: str):
    _validate_conv_id(conv_id)
    try:
        ca_client.delete_conversation(conv_id)
        return {"status": "deleted"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/conversations/{conv_id}/messages")
def get_messages(conv_id: str):
    _validate_conv_id(conv_id)
    try:
        return ca_client.list_messages(conv_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/conversations/{conv_id}/chat")
def chat(conv_id: str, body: ChatRequest):
    _validate_conv_id(conv_id)
    return StreamingResponse(
        ca_client.chat_stream(conv_id, body.message),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@app.get("/api/schema")
def get_schema():
    try:
        return ca_client.get_schema()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


STATIC_DIR = os.path.join(os.path.dirname(__file__), "..", "static")
if os.path.isdir(STATIC_DIR):
    app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
