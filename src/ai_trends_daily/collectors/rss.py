"""RSS/Atom feed collection."""

from __future__ import annotations

import logging
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from html import unescape
from re import sub

from ai_trends_daily.config import Settings
from ai_trends_daily.models import RawItem

from .base import Collector, get_text

LOGGER = logging.getLogger(__name__)


def _clean_html(value: str | None) -> str:
    if not value:
        return ""
    return unescape(sub(r"<[^>]+>", " ", value)).strip()


def _first_text(element: ET.Element, names: tuple[str, ...]) -> str:
    for name in names:
        found = element.find(name)
        if found is not None and found.text:
            return found.text.strip()
    return ""


def _link(element: ET.Element) -> str:
    rss_link = _first_text(element, ("link",))
    if rss_link:
        return rss_link
    for child in element:
        if child.tag.endswith("link") and child.attrib.get("href"):
            return child.attrib["href"]
    return ""


def _published(element: ET.Element):
    raw = _first_text(element, ("pubDate", "published", "updated"))
    if not raw:
        return None
    try:
        return parsedate_to_datetime(raw)
    except (TypeError, ValueError):
        return None


class RssCollector(Collector):
    name = "rss"

    def collect(self, settings: Settings) -> list[RawItem]:
        items: list[RawItem] = []
        for feed_url in settings.rss_feeds:
            try:
                items.extend(self._collect_feed(feed_url, settings.max_items_per_source))
            except Exception as exc:  # noqa: BLE001 - keep one bad feed from stopping the run.
                LOGGER.warning("RSS feed failed: %s: %s", feed_url, exc)
        items = items[: settings.max_items_per_source]
        LOGGER.info("Collected %s RSS items", len(items))
        return items

    def _collect_feed(self, feed_url: str, limit: int) -> list[RawItem]:
        raw_xml = get_text(feed_url)
        root = ET.fromstring(raw_xml)
        candidates = root.findall(".//item") or root.findall(".//{*}entry")
        items: list[RawItem] = []
        for element in candidates[:limit]:
            title = _first_text(element, ("title", "{*}title")) or "Untitled RSS item"
            content = (
                _first_text(element, ("description", "{*}summary", "{*}content"))
                or title
            )
            url = _link(element)
            external_id = _first_text(element, ("guid", "id", "{*}id")) or url or title
            items.append(
                RawItem(
                    source=self.name,
                    external_id=f"{feed_url}:{external_id}",
                    title=_clean_html(title),
                    url=url,
                    content=_clean_html(content),
                    published_at=_published(element),
                    metadata={"feed_url": feed_url},
                )
            )
        return items

