"""GitHub issue collection."""

from __future__ import annotations

import logging
from datetime import datetime, timezone

from ai_trends_daily.config import Settings
from ai_trends_daily.models import RawItem

from .base import Collector, get_json, parse_datetime, utc_since

LOGGER = logging.getLogger(__name__)


class GitHubCollector(Collector):
    name = "github"

    def collect(self, settings: Settings) -> list[RawItem]:
        since = utc_since(settings.lookback_hours).strftime("%Y-%m-%dT%H:%M:%SZ")
        query = f'(AI OR LLM OR agent OR "OpenAI") type:issue created:>{since}'
        headers = {"Accept": "application/vnd.github+json"}
        if settings.github_token:
            headers["Authorization"] = f"Bearer {settings.github_token}"

        payload = get_json(
            "https://api.github.com/search/issues",
            headers=headers,
            params={
                "q": query,
                "sort": "created",
                "order": "desc",
                "per_page": settings.max_items_per_source,
            },
        )
        records = payload.get("items", []) if isinstance(payload, dict) else []
        items: list[RawItem] = []
        for record in records:
            created = parse_datetime(record.get("created_at"))
            if created is not None and created.tzinfo is None:
                created = created.replace(tzinfo=timezone.utc)
            labels = [label.get("name") for label in record.get("labels", []) if isinstance(label, dict)]
            items.append(
                RawItem(
                    source=self.name,
                    external_id=str(record.get("id") or record.get("html_url")),
                    title=str(record.get("title") or "Untitled GitHub issue"),
                    url=str(record.get("html_url") or ""),
                    content=str(record.get("body") or record.get("title") or ""),
                    author=(record.get("user") or {}).get("login"),
                    published_at=created,
                    metadata={
                        "comments": record.get("comments"),
                        "state": record.get("state"),
                        "labels": labels,
                        "repository_url": record.get("repository_url"),
                    },
                )
            )
        LOGGER.info("Collected %s GitHub items", len(items))
        return items
