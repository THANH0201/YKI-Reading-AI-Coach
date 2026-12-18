# backend/llms/groq_client.py

from typing import Optional

from langchain_groq import ChatGroq

from backend.config.settings import settings


def get_groq_llm(
    *,
    temperature: Optional[float] = None,
    max_completion_tokens: Optional[int] = None,
):
    kwargs = {
        "model": settings.GROQ_MODEL,
        "temperature": settings.TEMPERATURE if temperature is None else temperature,
        "timeout": 15,
        "max_retries": 0,
    }
    if max_completion_tokens is not None:
        kwargs["max_tokens"] = max_completion_tokens
    if settings.GROQ_API_KEY:
        kwargs["api_key"] = settings.GROQ_API_KEY
    return ChatGroq(**kwargs)


def ask_groq(
    prompt: str,
    *,
    temperature: Optional[float] = None,
    response_format: Optional[dict] = None,
    max_completion_tokens: Optional[int] = None,
) -> dict:
    del response_format
    if not isinstance(prompt, str) or not prompt.strip():
        return {"success": False, "error": "Prompt is empty."}
    if not settings.GROQ_API_KEY:
        return {
            "success": False,
            "error": "GROQ_API_KEY is not configured.",
        }

    try:
        result = get_groq_llm(
            temperature=temperature,
            max_completion_tokens=max_completion_tokens,
        ).invoke(prompt)
        content = getattr(result, "content", result)
        if isinstance(content, list):
            content = "".join(
                item.get("text", "")
                if isinstance(item, dict)
                else str(item)
                for item in content
            )
        if not isinstance(content, str) or not content.strip():
            return {"success": False, "error": "The AI provider returned no text."}
        return {"success": True, "content": content}
    except Exception as error:
        return {"success": False, "error": str(error)}
