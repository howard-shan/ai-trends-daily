"""Runtime configuration loaded from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from .exceptions import ConfigurationError


DEFAULT_RSS_FEEDS: tuple[str, ...] = (
    "https://openai.com/news/rss.xml",
    "https://hnrss.org/frontpage",
    "https://techcrunch.com/category/artificial-intelligence/feed/",
    "https://www.producthunt.com/feed",
    "https://github.blog/feed/",
)


def _get_int(name: str, default: int) -> int:
    raw_value = os.getenv(name)
    if raw_value is None or raw_value == "":
        return default
    try:
        return int(raw_value)
    except ValueError as exc:
        raise ConfigurationError(f"{name} must be an integer") from exc


def _get_bool(name: str, default: bool) -> bool:
    raw_value = os.getenv(name)
    if raw_value is None or raw_value == "":
        return default
    return raw_value.strip().lower() in {"1", "true", "yes", "y", "on"}


def _get_csv(name: str, default: tuple[str, ...]) -> tuple[str, ...]:
    raw_value = os.getenv(name)
    if raw_value is None or raw_value.strip() == "":
        return default
    return tuple(value.strip() for value in raw_value.split(",") if value.strip())


@dataclass(frozen=True, slots=True)
class Settings:
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"
    openai_base_url: str = "https://api.openai.com/v1"

    github_token: str | None = None

    reddit_client_id: str | None = None
    reddit_client_secret: str | None = None
    reddit_user_agent: str = "ai-trends-daily/0.1"

    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_username: str | None = None
    smtp_password: str | None = None
    email_from: str | None = None
    email_to: str = "shanwenhao668@gmail.com"

    sqlite_path: Path = Path("data/trends.sqlite3")
    report_output_dir: Path = Path("reports")
    log_level: str = "INFO"
    log_file: Path | None = Path("logs/app.log")

    timezone: str = "Asia/Shanghai"
    daily_run_time: str = "08:00"

    max_items_per_source: int = 30
    lookback_hours: int = 24
    rss_feeds: tuple[str, ...] = field(default_factory=lambda: DEFAULT_RSS_FEEDS)
    enable_llm_fallback: bool = True

    @classmethod
    def from_env(cls) -> "Settings":
        log_file_raw = os.getenv("LOG_FILE", "logs/app.log").strip()
        return cls(
            openai_api_key=os.getenv("OPENAI_API_KEY") or None,
            openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            openai_base_url=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/"),
            github_token=os.getenv("GITHUB_TOKEN") or None,
            reddit_client_id=os.getenv("REDDIT_CLIENT_ID") or None,
            reddit_client_secret=os.getenv("REDDIT_CLIENT_SECRET") or None,
            reddit_user_agent=os.getenv("REDDIT_USER_AGENT", "ai-trends-daily/0.1"),
            smtp_host=os.getenv("SMTP_HOST", "smtp.gmail.com"),
            smtp_port=_get_int("SMTP_PORT", 587),
            smtp_username=os.getenv("SMTP_USERNAME") or None,
            smtp_password=os.getenv("SMTP_PASSWORD") or None,
            email_from=os.getenv("EMAIL_FROM") or os.getenv("SMTP_USERNAME") or None,
            email_to=os.getenv("EMAIL_TO", "shanwenhao668@gmail.com"),
            sqlite_path=Path(os.getenv("SQLITE_PATH", "data/trends.sqlite3")),
            report_output_dir=Path(os.getenv("REPORT_OUTPUT_DIR", "reports")),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
            log_file=Path(log_file_raw) if log_file_raw else None,
            timezone=os.getenv("TIMEZONE", "Asia/Shanghai"),
            daily_run_time=os.getenv("DAILY_RUN_TIME", "08:00"),
            max_items_per_source=_get_int("MAX_ITEMS_PER_SOURCE", 30),
            lookback_hours=_get_int("LOOKBACK_HOURS", 24),
            rss_feeds=_get_csv("RSS_FEEDS", DEFAULT_RSS_FEEDS),
            enable_llm_fallback=_get_bool("ENABLE_LLM_FALLBACK", True),
        )

    def validate_email(self) -> None:
        missing = [
            name
            for name, value in {
                "SMTP_USERNAME": self.smtp_username,
                "SMTP_PASSWORD": self.smtp_password,
                "EMAIL_FROM": self.email_from,
                "EMAIL_TO": self.email_to,
            }.items()
            if not value
        ]
        if missing:
            raise ConfigurationError(
                "Email sending requires these environment variables: " + ", ".join(missing)
            )

