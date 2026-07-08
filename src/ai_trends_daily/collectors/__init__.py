"""Data collectors."""

from .base import Collector
from .github import GitHubCollector
from .hackernews import HackerNewsCollector
from .reddit import RedditCollector
from .rss import RssCollector

__all__ = [
    "Collector",
    "GitHubCollector",
    "HackerNewsCollector",
    "RedditCollector",
    "RssCollector",
]

