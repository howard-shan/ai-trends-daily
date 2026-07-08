"""Minimal OpenAI API client using the Python standard library."""

from __future__ import annotations

import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from ai_trends_daily.config import Settings
from ai_trends_daily.exceptions import LlmError
from ai_trends_daily.models import Trend

from .prompts import build_daily_summary_prompt


class OpenAIReportClient:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def build_daily_summary(self, report_date: str, trends: list[Trend]) -> str | None:
        if not self._settings.openai_api_key:
            if self._settings.enable_llm_fallback:
                return None
            raise LlmError("OPENAI_API_KEY is required when LLM fallback is disabled")

        payload = {
            "model": self._settings.openai_model,
            "messages": [
                {"role": "system", "content": "你只输出中文分析，不输出无关说明。"},
                {"role": "user", "content": build_daily_summary_prompt(report_date, trends)},
            ],
            "temperature": 0.2,
        }
        request = Request(
            f"{self._settings.openai_base_url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self._settings.openai_api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urlopen(request, timeout=45) as response:
                raw_response = response.read().decode("utf-8")
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise LlmError(f"OpenAI API returned HTTP {exc.code}: {detail[:300]}") from exc
        except (URLError, TimeoutError) as exc:
            raise LlmError(f"OpenAI API request failed: {exc}") from exc

        try:
            data = json.loads(raw_response)
            return str(data["choices"][0]["message"]["content"]).strip()
        except (KeyError, IndexError, json.JSONDecodeError, TypeError) as exc:
            raise LlmError("OpenAI API response did not match expected chat format") from exc

