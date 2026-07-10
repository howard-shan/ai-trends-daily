"""Reddit collection with a public JSON fallback."""

from __future__ import annotations

import logging
from datetime import timezone

from ai_trends_daily.config import Settings
from ai_trends_daily.models import RawItem

from .base import Collector, get_json

LOGGER = logging.getLogger(__name__)


class RedditCollector(Collector):
    name = "reddit"

    def collect(self, settings: Settings) -> list[RawItem]:
        if not settings.reddit_client_id or not settings.reddit_client_secret:
            LOGGER.info("Reddit API credentials not configured; using public JSON endpoint")

        headers = {"User-Agent": settings.reddit_user_agent}
        payload = get_json(
            "https://www.reddit.com/r/artificial+MachineLearning+ChatGPT+LocalLLaMA/search.json",
            headers=headers,
            params={
                "q": "AI OR LLM OR agent OR automation",
                "restrict_sr": 1,
                "sort": "new",
                "t": "day",
                "limit": settings.max_items_per_source,
            },
        )
        children = ((payload.get("data") or {}).get("children") or []) if isinstance(payload, dict) else []
        items: list[RawItem] = []
        for child in children:
            data = child.get("data", {})
            created_utc = data.get("created_utc")
            published_at = None
            if isinstance(created_utc, (int, float)):
                published_at = __import__("datetime").datetime.fromtimestamp(
                    created_utc,
                    tz=timezone.utc,
                )
            permalink = data.get("permalink") or ""
            url = f"https://www.reddit.com{permalink}" if permalink.startswith("/") else str(data.get("url") or "")
            title = str(data.get("title") or "Untitled Reddit post")
            items.append(
                RawItem(
                    source=self.name,
                    external_id=str(data.get("id") or url),
                    title=title,
                    url=url,
                    content=str(data.get("selftext") or title),
                    author=data.get("author"),
                    published_at=published_at,
                    metadata={
                        "subreddit": data.get("subreddit"),
                        "score": data.get("score"),
                        "num_comments": data.get("num_comments"),
                    },
                )
            )
        LOGGER.info("Collected %s Reddit items", len(items))
        return items
