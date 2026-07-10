"""Collector interface and HTTP helpers."""

from __future__ import annotations

import json
import logging
from abc import ABC, abstractmethod
from datetime import datetime, timedelta, timezone
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from ai_trends_daily.config import Settings
from ai_trends_daily.exceptions import CollectorError
from ai_trends_daily.models import RawItem

LOGGER = logging.getLogger(__name__)


class Collector(ABC):
    name: str

    @abstractmethod
    def collect(self, settings: Settings) -> list[RawItem]:
        """Collect raw items from one source."""


def utc_since(hours: int) -> datetime:
    return datetime.now(timezone.utc) - timedelta(hours=hours)


def parse_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    normalized = value.replace("Z", "+00:00")
    try:
        return datetime.fromisoformat(normalized)
    except ValueError:
        return None


def get_json(
    url: str,
    *,
    headers: dict[str, str] | None = None,
    params: dict[str, str | int] | None = None,
    timeout: int = 20,
) -> Any:
    if params:
        separator = "&" if "?" in url else "?"
        url = f"{url}{separator}{urlencode(params)}"

    request = Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "ai-trends-daily/0.1",
            **(headers or {}),
        },
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            payload = response.read().decode("utf-8")
    except HTTPError as exc:
        raise CollectorError(f"HTTP {exc.code} while requesting {url}") from exc
    except URLError as exc:
        raise CollectorError(f"Network error while requesting {url}: {exc.reason}") from exc
    except TimeoutError as exc:
        raise CollectorError(f"Timeout while requesting {url}") from exc

    try:
        return json.loads(payload)
    except json.JSONDecodeError as exc:
        LOGGER.debug("Invalid JSON payload from %s: %s", url, payload[:500])
        raise CollectorError(f"Invalid JSON from {url}") from exc


def get_text(url: str, *, headers: dict[str, str] | None = None, timeout: int = 20) -> str:
    request = Request(
        url,
        headers={
            "Accept": "application/rss+xml, application/xml, text/xml, text/plain",
            "User-Agent": "ai-trends-daily/0.1",
            **(headers or {}),
        },
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            return response.read().decode("utf-8", errors="replace")
    except HTTPError as exc:
        raise CollectorError(f"HTTP {exc.code} while requesting {url}") from exc
    except URLError as exc:
        raise CollectorError(f"Network error while requesting {url}: {exc.reason}") from exc
    except TimeoutError as exc:
        raise CollectorError(f"Timeout while requesting {url}") from exc
