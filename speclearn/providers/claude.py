import os
from typing import Any

import httpx

from speclearn.providers.base import BaseProvider, ProviderError

CLAUDE_MODEL = "claude-sonnet-4-6"
CLAUDE_API_URL = "https://api.anthropic.com/v1/messages"
ANTHROPIC_VERSION = "2023-06-01"


class ClaudeProvider(BaseProvider):
    def __init__(self, api_key: str | None = None) -> None:
        self._api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        if not self._api_key:
            raise ProviderError(
                "ANTHROPIC_API_KEY not set. Run: export ANTHROPIC_API_KEY=your-key-here"
            )

    def generate(
        self,
        prompt: str,
        system: str = "",
        max_tokens: int = 4096,
    ) -> str:
        headers = {
            "x-api-key": self._api_key or "",
            "anthropic-version": ANTHROPIC_VERSION,
            "content-type": "application/json",
        }
        body: dict[str, Any] = {
            "model": CLAUDE_MODEL,
            "max_tokens": max_tokens,
            "messages": [{"role": "user", "content": prompt}],
        }
        if system:
            body["system"] = system

        try:
            with httpx.Client() as client:
                response = client.post(CLAUDE_API_URL, headers=headers, json=body)
        except httpx.TimeoutException as exc:
            raise ProviderError("Request timed out. Check your network connection.") from exc

        if response.status_code == 401:
            raise ProviderError("Invalid API key. Check ANTHROPIC_API_KEY.")
        if response.status_code == 429:
            raise ProviderError("Rate limit reached. Wait a moment and retry.")
        if not response.is_success:
            error_data: dict[str, Any] = response.json()
            message = error_data.get("error", {}).get("message", "Unknown error")
            raise ProviderError(f"API error {response.status_code}: {message}")

        data: dict[str, Any] = response.json()
        return str(data["content"][0]["text"])

    def estimate_tokens(self, text: str) -> int:
        return max(0, len(text) // 4)
