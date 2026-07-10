"""Hacker News collection via Algolia's public API."""

from __future__ import annotations

import logging
from datetime import timezone

from ai_trends_daily.config import Settings
from ai_trends_daily.models import RawItem

from .base import Collector, get_json, parse_datetime, utc_since

LOGGER = logging.getLogger(__name__)


class HackerNewsCollector(Collector):
    name = "hackernews"

    def collect(self, settings: Settings) -> list[RawItem]:
        query = "AI OR LLM OR agent OR automation OR OpenAI"
        since = int(utc_since(settings.lookback_hours).timestamp())
        payload = get_json(
            "https://hn.algolia.com/api/v1/search_by_date",
            params={
                "query": query,
                "tags": "story,comment",
                "numericFilters": f"created_at_i>{since}",
                "hitsPerPage": settings.max_items_per_source,
            },
        )
        hits = payload.get("hits", []) if isinstance(payload, dict) else []
        items: list[RawItem] = []
        for hit in hits:
            title = hit.get("title") or hit.get("story_title") or "Untitled HN item"
            url = hit.get("url") or hit.get("story_url") or f"https://news.ycombinator.com/item?id={hit.get('objectID')}"
            content = hit.get("comment_text") or hit.get("story_text") or title
            created = parse_datetime(hit.get("created_at"))
            if created is not None and created.tzinfo is None:
                created = created.replace(tzinfo=timezone.utc)
            items.append(
                RawItem(
                    source=self.name,
                    external_id=str(hit.get("objectID", url)),
                    title=str(title),
                    url=str(url),
                    content=str(content),
                    author=hit.get("author"),
                    published_at=created,
                    metadata={"points": hit.get("points"), "num_comments": hit.get("num_comments")},
                )
            )
        LOGGER.info("Collected %s Hacker News items", len(items))
        return items
