# app/core/llm/groq_client.py
from __future__ import annotations

from typing import Any, Dict, List, Optional

import httpx

from app.config import settings


class GroqClient:
    """
    Minimal Groq Chat Completions client (OpenAI-compatible).
    Endpoint: https://api.groq.com/openai/v1/chat/completions
    """

    def __init__(self) -> None:
        if not settings.groq_api_key:
            raise RuntimeError("GROQ_API_KEY is missing. Set it in your .env file.")

        self.base_url = "https://api.groq.com/openai/v1"
        self.headers = {
            "Authorization": f"Bearer {settings.groq_api_key}",
            "Content-Type": "application/json",
        }

        # Reuse ONE async client for the whole app lifetime
        self._client: Optional[httpx.AsyncClient] = httpx.AsyncClient(
            timeout=httpx.Timeout(60.0),
            headers=self.headers,
        )

    async def chat_async(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> Dict[str, Any]:
        if self._client is None:
            # If closed and someone still calls it
            self._client = httpx.AsyncClient(timeout=httpx.Timeout(60.0), headers=self.headers)

        payload = {
            "model": model or settings.groq_model,
            "messages": messages,
            "temperature": settings.groq_temperature if temperature is None else temperature,
            "max_tokens": settings.groq_max_tokens if max_tokens is None else max_tokens,
        }

        url = f"{self.base_url}/chat/completions"
        r = await self._client.post(url, json=payload)
        r.raise_for_status()
        return r.json()

    # Keep a sync version ONLY if you still need it somewhere else.
    # Otherwise you can delete it.
    def chat(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> Dict[str, Any]:
        payload = {
            "model": model or settings.groq_model,
            "messages": messages,
            "temperature": settings.groq_temperature if temperature is None else temperature,
            "max_tokens": settings.groq_max_tokens if max_tokens is None else max_tokens,
        }

        url = f"{self.base_url}/chat/completions"
        with httpx.Client(timeout=60.0, headers=self.headers) as client:
            r = client.post(url, json=payload)
            r.raise_for_status()
            return r.json()

    async def complete(self, prompt: str) -> str:
        """
        Method expected by ReActRunner.
        Returns assistant text content.
        """
        messages = [
            {"role": "system", "content": "You are an agent that can use tools and must follow instructions."},
            {"role": "user", "content": prompt},
        ]
        data = await self.chat_async(messages=messages)
        return self.extract_text(data)

    async def aclose(self) -> None:
        """
        Close the reused AsyncClient on app shutdown.
        """
        if self._client is not None:
            await self._client.aclose()
            self._client = None

    @staticmethod
    def extract_text(resp: Dict[str, Any]) -> str:
        # OpenAI-compatible structure
        return resp["choices"][0]["message"]["content"]
