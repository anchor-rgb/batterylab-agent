from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import requests
from dotenv import load_dotenv


@dataclass
class LLMResult:
    content: str
    model: str
    usage: dict[str, Any]


class OpenRouterProvider:
    def __init__(self) -> None:
        env_path = Path(__file__).resolve().parents[1] / ".env"
        load_dotenv(dotenv_path=env_path)

        self.api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
        self.base_url = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1").strip().rstrip("/")
        self.model = os.getenv("OPENROUTER_MODEL", "openrouter/free").strip()

        if not self.api_key:
            raise RuntimeError("OPENROUTER_API_KEY is missing. Please set it in .env.")

    def chat(self, messages: list[dict[str, str]], max_tokens: int = 1400, temperature: float = 0.4) -> LLMResult:
        response = requests.post(
            f"{self.base_url}/chat/completions",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "http://localhost:8501",
                "X-OpenRouter-Title": "Battery Research Agent",
            },
            json={
                "model": self.model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
            },
            timeout=90,
        )

        try:
            data = response.json()
        except ValueError as exc:
            raise RuntimeError(f"OpenRouter returned non-JSON text: {response.text}") from exc

        if response.status_code != 200:
            raise RuntimeError(f"OpenRouter error {response.status_code}: {data}")

        choices = data.get("choices") or []
        if not choices:
            raise RuntimeError(f"OpenRouter response has no choices: {data}")

        message = choices[0].get("message") or {}
        content = self._extract_content(message, choices[0])
        if not content:
            finish_reason = choices[0].get("finish_reason", "unknown")
            raise RuntimeError(
                "OpenRouter returned an empty answer. "
                f"Model: {data.get('model', self.model)}, finish_reason: {finish_reason}. "
                "Please click generate again, or change OPENROUTER_MODEL to another free model."
            )

        return LLMResult(
            content=content,
            model=data.get("model", self.model),
            usage=data.get("usage", {}),
        )

    @staticmethod
    def _extract_content(message: dict[str, Any], choice: dict[str, Any]) -> str:
        raw_content = message.get("content")

        if isinstance(raw_content, str):
            return raw_content.strip()

        if isinstance(raw_content, list):
            parts = []
            for item in raw_content:
                if isinstance(item, str):
                    parts.append(item)
                elif isinstance(item, dict):
                    text = item.get("text") or item.get("content")
                    if text:
                        parts.append(str(text))
            return "\n".join(parts).strip()

        for key in ("reasoning", "refusal"):
            value = message.get(key)
            if isinstance(value, str) and value.strip():
                return value.strip()

        text = choice.get("text")
        if isinstance(text, str):
            return text.strip()

        return ""
