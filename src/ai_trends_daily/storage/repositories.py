"""Repository methods for daily report persistence."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime

from ai_trends_daily.models import RawItem, Signal, Trend


def _dt(value: datetime | None) -> str | None:
    return value.isoformat() if value else None


class DailyRepository:
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._connection = connection

    def save_raw_items(self, items: list[RawItem]) -> None:
        self._connection.executemany(
            """
            INSERT OR IGNORE INTO raw_items
            (source, external_id, title, url, content, author, published_at, metadata_json)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    item.source,
                    item.external_id,
                    item.title,
                    item.url,
                    item.content,
                    item.author,
                    _dt(item.published_at),
                    json.dumps(item.metadata, ensure_ascii=False),
                )
                for item in items
            ],
        )
        self._connection.commit()

    def save_signals(self, signals: list[Signal], report_date: str) -> None:
        self._connection.executemany(
            """
            INSERT INTO signals
            (source, external_id, title, evidence, url, category, keywords_json, score, published_at, report_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    signal.source,
                    signal.external_id,
                    signal.title,
                    signal.evidence,
                    signal.url,
                    signal.category.value,
                    json.dumps(signal.keywords, ensure_ascii=False),
                    signal.score,
                    _dt(signal.published_at),
                    report_date,
                )
                for signal in signals
            ],
        )
        self._connection.commit()

    def save_trends(self, trends: list[Trend], report_date: str) -> None:
        for trend in trends:
            trend_id = self._upsert_trend(trend, report_date)
            self._connection.execute(
                """
                INSERT OR REPLACE INTO trend_snapshots
                (trend_id, report_date, score, signal_count, summary)
                VALUES (?, ?, ?, ?, ?)
                """,
                (trend_id, report_date, trend.score, len(trend.signals), trend.summary),
            )
        self._connection.commit()

    def save_report(self, report_date: str, file_path: str, sent_email: bool) -> None:
        self._connection.execute(
            """
            INSERT OR REPLACE INTO reports (report_date, file_path, sent_email)
            VALUES (?, ?, ?)
            """,
            (report_date, file_path, 1 if sent_email else 0),
        )
        self._connection.commit()

    def previous_trend_scores(self, report_date: str) -> dict[str, float]:
        rows = self._connection.execute(
            """
            SELECT t.title, s.score
            FROM trend_snapshots s
            JOIN trends t ON t.id = s.trend_id
            WHERE s.report_date < ?
            ORDER BY s.report_date DESC
            """,
            (report_date,),
        ).fetchall()
        scores: dict[str, float] = {}
        for row in rows:
            scores.setdefault(str(row["title"]), float(row["score"]))
        return scores

    def _upsert_trend(self, trend: Trend, report_date: str) -> int:
        self._connection.execute(
            """
            INSERT INTO trends (title, category, keywords_json, first_seen_date, last_seen_date)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(title, category) DO UPDATE SET
                keywords_json = excluded.keywords_json,
                last_seen_date = excluded.last_seen_date
            """,
            (
                trend.title,
                trend.category.value,
                json.dumps(trend.keywords, ensure_ascii=False),
                report_date,
                report_date,
            ),
        )
        row = self._connection.execute(
            "SELECT id FROM trends WHERE title = ? AND category = ?",
            (trend.title, trend.category.value),
        ).fetchone()
        if row is None:
            raise RuntimeError("Failed to fetch trend after upsert")
        return int(row["id"])

