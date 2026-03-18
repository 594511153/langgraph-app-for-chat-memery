from typing import List, Dict
import httpx

from .config import settings


SYSTEM_PROMPT = (
    "你是一个专业、简洁、连续对话的中文助手。"
    "优先结合已有上下文继续回答。"
)


def build_messages(history: List[Dict[str, str]]) -> List[Dict[str, str]]:
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(history)
    return messages


async def generate_reply(history: List[Dict[str, str]]) -> str:
    if not settings.llm_enabled:
        last_user = next((m["content"] for m in reversed(history) if m["role"] == "user"), "")
        return (
            "当前未配置 OpenAI 兼容模型接口，所以这是演示回复。\n\n"
            f"你刚刚说的是：{last_user}\n\n"
            "配置 OPENAI_BASE_URL、OPENAI_API_KEY、OPENAI_MODEL 后，"
            "这里会自动切换为真实模型对话。"
        )

    payload = {
        "model": settings.openai_model,
        "messages": build_messages(history),
        "temperature": 0.2,
    }

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {settings.openai_api_key or 'EMPTY'}",
    }

    url = settings.openai_base_url.rstrip("/") + "/chat/completions"

    async with httpx.AsyncClient(timeout=settings.openai_timeout) as client:
        response = await client.post(url, json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()

    try:
        return data["choices"][0]["message"]["content"]
    except Exception:
        return str(data)
