from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .config import settings
from .llm import generate_reply
from .models import ChatRequest, ChatResponse, RenameConversationRequest
from .store import ChatStore

ROOT_DIR = Path(__file__).resolve().parents[2]
FRONTEND_DIR = ROOT_DIR / "frontend"

app = FastAPI(title=settings.app_name)
store = ChatStore(str(ROOT_DIR / "backend" / "data" / "store.json"))

app.mount("/assets", StaticFiles(directory=str(FRONTEND_DIR)), name="assets")


@app.get("/")
def index():
    return FileResponse(str(FRONTEND_DIR / "index.html"))


@app.get("/api/health")
def health():
    return {"ok": True, "llm_enabled": settings.llm_enabled, "app_name": settings.app_name}


@app.get("/api/conversations")
def list_conversations():
    return [
        {
            "id": c.id,
            "title": c.title,
            "created_at": c.created_at,
            "updated_at": c.updated_at,
            "message_count": len(c.messages),
        }
        for c in store.list_conversations()
    ]


@app.post("/api/conversations")
def create_conversation():
    conv = store.create_conversation()
    return {
        "id": conv.id,
        "title": conv.title,
        "created_at": conv.created_at,
        "updated_at": conv.updated_at,
    }


@app.get("/api/conversations/{conversation_id}")
def get_conversation(conversation_id: str):
    try:
        conv = store.get_conversation(conversation_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Conversation not found")

    return {
        "id": conv.id,
        "title": conv.title,
        "created_at": conv.created_at,
        "updated_at": conv.updated_at,
        "messages": conv.messages,
    }


@app.patch("/api/conversations/{conversation_id}")
def rename_conversation(conversation_id: str, req: RenameConversationRequest):
    try:
        conv = store.rename_conversation(conversation_id, req.title)
    except KeyError:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return {
        "id": conv.id,
        "title": conv.title,
        "updated_at": conv.updated_at,
    }


@app.delete("/api/conversations/{conversation_id}")
def delete_conversation(conversation_id: str):
    store.delete_conversation(conversation_id)
    return {"ok": True}


@app.post("/api/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    if not req.message.strip():
        raise HTTPException(status_code=400, detail="message cannot be empty")

    try:
        store.get_conversation(req.conversation_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Conversation not found")

    store.add_message(req.conversation_id, "user", req.message.strip())
    conv = store.get_conversation(req.conversation_id)

    history = [{"role": m.role, "content": m.content} for m in conv.messages]
    reply = await generate_reply(history)

    conv = store.add_message(req.conversation_id, "assistant", reply)
    assistant_message = conv.messages[-1]

    return ChatResponse(
        conversation_id=req.conversation_id,
        assistant_message=assistant_message,
        title=conv.title,
    )
