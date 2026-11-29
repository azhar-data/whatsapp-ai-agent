"""FastAPI service used by the n8n workflow and Streamlit dashboard."""
import re
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, Header, HTTPException, UploadFile, File
from pydantic import BaseModel, Field
from .config import BACKEND_API_KEY, MAX_MESSAGE_LENGTH, KNOWLEDGE_BASE_DIR, BASE_DIR
from .database import (
    init_db, save_message, recent_messages, list_contacts, set_handoff,
    handoff_enabled, metrics, log_event, recent_logs,
)
from .sentiment import analyze_sentiment
from .rag_engine import retrieve, ingest_file
from .ai_engine import generate_reply


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    KNOWLEDGE_BASE_DIR.mkdir(parents=True, exist_ok=True)
    # Index the repository profile on startup so the existing personal KB is searchable.
    profile_path = BASE_DIR / "knowledge_base" / "azhar_profile.md"
    if profile_path.exists():
        ingest_file(profile_path)
    yield


app = FastAPI(
    title="Azhar AI WhatsApp Backend",
    version="2.0.0",
    description="Conversation memory, sentiment analysis, document retrieval and analytics for the WhatsApp AI Agent.",
    lifespan=lifespan,
)


def verify_key(x_api_key: str | None):
    if BACKEND_API_KEY and x_api_key != BACKEND_API_KEY:
        raise HTTPException(status_code=401, detail="Invalid backend API key")


class HandoffUpdate(BaseModel):
    enabled: bool


class ChatRequest(BaseModel):
    model: str = "gemini-2.5-flash"
    messages: list[dict] = Field(default_factory=list)
    metadata: dict = Field(default_factory=dict)


def _message_from_request(payload: ChatRequest):
    metadata = payload.metadata or {}
    incoming = str(metadata.get("incomingText") or "")
    sender = str(metadata.get("senderName") or "Contact")
    contact = str(metadata.get("contactId") or metadata.get("to") or sender)
    if not incoming:
        user_text = next((str(m.get("content", "")) for m in reversed(payload.messages) if m.get("role") == "user"), "")
        match = re.search(r"Message:\s*(.*)", user_text, flags=re.DOTALL | re.IGNORECASE)
        incoming = match.group(1).strip() if match else user_text.strip()
        name_match = re.search(r"Sender:\s*(.*?)\n", user_text)
        if name_match:
            sender = name_match.group(1).strip()
    return contact[:160], sender[:100], incoming.strip()


@app.get("/health")
def health():
    return {"status": "ok", "service": "azhar-whatsapp-ai-backend", "version": "2.0.0"}


@app.post("/v1/chat/completions")
async def chat_completions(payload: ChatRequest, x_api_key: str | None = Header(default=None)):
    verify_key(x_api_key)
    contact, sender, incoming = _message_from_request(payload)
    if not incoming:
        raise HTTPException(status_code=422, detail="Incoming message is empty")
    if len(incoming) > MAX_MESSAGE_LENGTH:
        raise HTTPException(status_code=413, detail="Message exceeds configured size limit")
    if handoff_enabled(contact):
        reply = "[NEEDS_APPROVAL]"
        log_event("INFO", "human_handoff_skipped_ai", contact)
        return {"id": "handoff", "object": "chat.completion", "choices": [{"index": 0, "message": {"role": "assistant", "content": reply}, "finish_reason": "stop"}]}
    started = time.perf_counter()
    analysis = analyze_sentiment(incoming)
    history = recent_messages(contact)
    context = retrieve(incoming)
    try:
        workflow_prompt = next((str(m.get("content", "")) for m in payload.messages if m.get("role") == "system"), "")
        reply = await generate_reply(incoming, sender, history, context, analysis, workflow_prompt)
        # Programmatic greeting guard: do not let the model prepend a reply to a greeting the user did not send.
        has_greeting = bool(re.search(r"\b(salam|assalam|aoa|slm)\b", incoming, re.I))
        if not has_greeting:
            reply = re.sub(r"^(?:wa?laikum\s+assalam|wa\s+alaikum\s+salam)[!,.\s-]*", "", reply, flags=re.I).strip()
        save_message(contact, sender, "incoming", incoming, analysis["sentiment"])
        save_message(contact, sender, "outgoing", reply)
        elapsed = round((time.perf_counter() - started) * 1000)
        log_event("INFO", "reply_generated", f"contact={contact}; sentiment={analysis['sentiment']}; urgent={analysis['urgent']}; latency_ms={elapsed}")
        return {"id": f"azhar-{int(time.time())}", "object": "chat.completion", "choices": [{"index": 0, "message": {"role": "assistant", "content": reply}, "finish_reason": "stop"}]}
    except Exception as exc:
        log_event("ERROR", "reply_generation_failed", str(exc))
        raise HTTPException(status_code=502, detail="AI reply generation failed; check backend logs and provider configuration") from exc


@app.get("/api/metrics")
def get_metrics(x_api_key: str | None = Header(default=None)):
    verify_key(x_api_key)
    return metrics()


@app.get("/api/contacts")
def get_contacts(x_api_key: str | None = Header(default=None)):
    verify_key(x_api_key)
    return list_contacts()


@app.post("/api/contacts/{contact_id}/handoff")
def update_handoff(contact_id: str, payload: HandoffUpdate, x_api_key: str | None = Header(default=None)):
    verify_key(x_api_key)
    set_handoff(contact_id, payload.enabled)
    log_event("INFO", "handoff_updated", f"{contact_id}: {payload.enabled}")
    return {"contact_id": contact_id, "handoff": payload.enabled}


@app.get("/api/logs")
def get_logs(limit: int = 100, x_api_key: str | None = Header(default=None)):
    verify_key(x_api_key)
    return recent_logs(max(1, min(limit, 500)))


@app.post("/api/knowledge/upload")
async def upload_knowledge(file: UploadFile = File(...), x_api_key: str | None = Header(default=None)):
    verify_key(x_api_key)
    suffix = "." + file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if suffix not in {".pdf", ".docx", ".txt", ".md", ".csv"}:
        raise HTTPException(status_code=415, detail="Only PDF, DOCX, TXT, MD and CSV files are supported")
    safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", file.filename)[:120]
    KNOWLEDGE_BASE_DIR.mkdir(parents=True, exist_ok=True)
    destination = KNOWLEDGE_BASE_DIR / safe_name
    content = await file.read()
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="File must be 10 MB or smaller")
    destination.write_bytes(content)
    try:
        chunks = ingest_file(destination)
    except Exception as exc:
        destination.unlink(missing_ok=True)
        raise HTTPException(status_code=422, detail=f"Could not read document: {exc}") from exc
    log_event("INFO", "knowledge_document_ingested", f"{safe_name}: {chunks} chunks")
    return {"filename": safe_name, "chunks_indexed": chunks}
