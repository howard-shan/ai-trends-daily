"""Deduplication helpers."""

from __future__ import annotations

import hashlib
import re

from ai_trends_daily.models import RawItem


def _fingerprint(item: RawItem) -> str:
    if item.url:
        key = item.url.lower().split("?")[0].rstrip("/")
    else:
        key = re.sub(r"\W+", " ", item.title.lower()).strip()
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


def dedupe_raw_items(items: list[RawItem]) -> list[RawItem]:
    seen: set[str] = set()
    unique_items: list[RawItem] = []
    for item in items:
        fingerprint = _fingerprint(item)
        if fingerprint in seen:
            continue
        seen.add(fingerprint)
        unique_items.append(item)
    return unique_items

