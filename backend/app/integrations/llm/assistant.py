"""OpenAI LLM and Vision/OCR adapter for the Seller Assistant."""

from openai import OpenAI

from app.core.config import settings


class SellerAssistantLLM:
    """Calls OpenAI API with enforced timeouts and graceful fallback."""

    def __init__(self, timeout_seconds: float = 15.0) -> None:
        self._client = (
            OpenAI(api_key=settings.OPENAI_API_KEY, timeout=timeout_seconds)
            if settings.OPENAI_API_KEY
            else None
        )

    def ask(self, system_prompt: str, user_prompt: str, model: str = "gpt-4o-mini") -> str:
        """Send a bounded completion request to OpenAI."""
        if self._client is None:
            return "AI assistant is not configured in this environment."
        response = self._client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        return response.choices[0].message.content or ""
