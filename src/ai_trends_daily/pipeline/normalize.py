"""Text normalization helpers."""

from __future__ import annotations

import re
from html import unescape

from ai_trends_daily.models import RawItem


_SPACE_RE = re.compile(r"\s+")
_TAG_RE = re.compile(r"<[^>]+>")


def normalize_text(value: str) -> str:
    value = _TAG_RE.sub(" ", value)
    value = unescape(value)
    value = _SPACE_RE.sub(" ", value)
    return value.strip()


def normalize_raw_item_text(item: RawItem) -> RawItem:
    return RawItem(
        source=item.source,
        external_id=item.external_id,
        title=normalize_text(item.title),
        url=item.url.strip(),
        content=normalize_text(item.content),
        author=item.author,
        published_at=item.published_at,
        metadata=item.metadata,
    )

