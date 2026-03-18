import json
import os
import threading
import uuid
from datetime import datetime
from typing import Dict, List

from .models import Conversation, Message


class ChatStore:
    def __init__(self, path: str):
        self.path = path
        self._lock = threading.Lock()
        self._data: Dict[str, Conversation] = {}
        self._load()

    def _load(self) -> None:
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        if not os.path.exists(self.path):
            self._persist()
            return

        with open(self.path, "r", encoding="utf-8") as f:
            raw = json.load(f) if os.path.getsize(self.path) > 0 else {"conversations": []}

        self._data = {}
        for item in raw.get("conversations", []):
            conv = Conversation.model_validate(item)
            self._data[conv.id] = conv

    def _persist(self) -> None:
        payload = {
            "conversations": [conv.model_dump(mode="json") for conv in self._data.values()]
        }
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)

    def list_conversations(self) -> List[Conversation]:
        with self._lock:
            return sorted(
                self._data.values(),
                key=lambda x: x.updated_at,
                reverse=True,
            )

    def create_conversation(self, title: str = "新会话") -> Conversation:
        with self._lock:
            conv = Conversation(id=str(uuid.uuid4()), title=title)
            self._data[conv.id] = conv
            self._persist()
            return conv

    def get_conversation(self, conversation_id: str) -> Conversation:
        with self._lock:
            conv = self._data.get(conversation_id)
            if conv is None:
                raise KeyError(f"Conversation not found: {conversation_id}")
            return conv

    def rename_conversation(self, conversation_id: str, title: str) -> Conversation:
        with self._lock:
            conv = self.get_conversation(conversation_id)
            conv.title = title.strip() or "未命名会话"
            conv.updated_at = datetime.utcnow()
            self._persist()
            return conv

    def delete_conversation(self, conversation_id: str) -> None:
        with self._lock:
            if conversation_id in self._data:
                del self._data[conversation_id]
                self._persist()

    def add_message(self, conversation_id: str, role: str, content: str) -> Conversation:
        with self._lock:
            conv = self.get_conversation(conversation_id)
            conv.messages.append(Message(role=role, content=content))
            conv.updated_at = datetime.utcnow()
            if conv.title == "新会话" and role == "user":
                conv.title = (content[:18] + "...") if len(content) > 18 else content
            self._persist()
            return conv
