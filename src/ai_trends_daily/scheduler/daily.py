"""Daily report orchestration."""

from __future__ import annotations

import logging
from zoneinfo import ZoneInfo
from datetime import datetime

from ai_trends_daily.collectors import GitHubCollector, HackerNewsCollector, RedditCollector, RssCollector
from ai_trends_daily.config import Settings
from ai_trends_daily.exceptions import AiTrendsDailyError
from ai_trends_daily.llm import OpenAIReportClient
from ai_trends_daily.models import RawItem, ReportResult
from ai_trends_daily.notifier import EmailNotifier
from ai_trends_daily.pipeline import cluster_signals, dedupe_raw_items, extract_signals, normalize_raw_item_text
from ai_trends_daily.report import build_markdown_report, save_markdown_report
from ai_trends_daily.storage import DailyRepository, connect, init_db

LOGGER = logging.getLogger(__name__)


def _report_date(settings: Settings) -> str:
    return datetime.now(ZoneInfo(settings.timezone)).date().isoformat()


def _collect_all(settings: Settings) -> list[RawItem]:
    collectors = [HackerNewsCollector(), GitHubCollector(), RedditCollector(), RssCollector()]
    items: list[RawItem] = []
    for collector in collectors:
        try:
            items.extend(collector.collect(settings))
        except AiTrendsDailyError as exc:
            LOGGER.warning("Collector %s failed: %s", collector.name, exc)
        except Exception as exc:  # noqa: BLE001 - isolate source-specific failures.
            LOGGER.exception("Unexpected collector failure in %s: %s", collector.name, exc)
    return items


def run_daily(settings: Settings, *, send_email: bool = True) -> ReportResult:
    report_date = _report_date(settings)
    LOGGER.info("Starting daily report run for %s", report_date)

    connection = connect(settings.sqlite_path)
    init_db(connection)
    repository = DailyRepository(connection)

    raw_items = _collect_all(settings)
    normalized_items = [normalize_raw_item_text(item) for item in raw_items]
    unique_items = dedupe_raw_items(normalized_items)
    LOGGER.info("Collected %s raw items; %s unique after dedupe", len(raw_items), len(unique_items))
    repository.save_raw_items(unique_items)

    signals = extract_signals(unique_items)
    trends = cluster_signals(signals)
    previous_scores = repository.previous_trend_scores(report_date)
    LOGGER.info("Extracted %s signals and %s trends", len(signals), len(trends))

    llm_summary = None
    try:
        llm_summary = OpenAIReportClient(settings).build_daily_summary(report_date, trends)
    except AiTrendsDailyError as exc:
        LOGGER.warning("LLM summary failed; using heuristic report body: %s", exc)

    markdown = build_markdown_report(
        report_date=report_date,
        trends=trends,
        previous_scores=previous_scores,
        source_count=len(unique_items),
        llm_summary=llm_summary,
    )
    report_path = save_markdown_report(settings.report_output_dir, report_date, markdown)

    repository.save_signals(signals, report_date)
    repository.save_trends(trends, report_date)

    sent_email = False
    if send_email:
        try:
            EmailNotifier(settings).send_report(
                subject=f"AI 真实需求趋势日报 - {report_date}",
                markdown=markdown,
                attachment_path=report_path,
            )
            sent_email = True
            LOGGER.info("Report email sent to %s", settings.email_to)
        except AiTrendsDailyError as exc:
            LOGGER.warning("Report saved but email failed: %s", exc)

    repository.save_report(report_date, str(report_path), sent_email)
    connection.close()
    LOGGER.info("Daily report completed: %s", report_path)
    return ReportResult(
        report_date=report_date,
        markdown=markdown,
        file_path=str(report_path),
        sent_email=sent_email,
    )

