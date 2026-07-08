from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from ai_trends_daily.models import DemandCategory, RawItem, Signal, Trend
from ai_trends_daily.storage import DailyRepository, connect, init_db


class SqliteRepositoryTest(unittest.TestCase):
    def test_saves_daily_entities(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            connection = connect(Path(temp_dir) / "trends.sqlite3")
            init_db(connection)
            repository = DailyRepository(connection)

            raw_item = RawItem("rss", "1", "AI need", "https://example.com", "need AI")
            signal = Signal(
                source="rss",
                external_id="1",
                title="AI need",
                evidence="need AI",
                url="https://example.com",
                category=DemandCategory.OTHER,
                keywords=("ai",),
                score=0.6,
            )
            trend = Trend(
                title="ai 相关真实需求",
                summary="summary",
                category=DemandCategory.OTHER,
                keywords=("ai",),
                score=0.7,
                signals=(signal,),
            )

            repository.save_raw_items([raw_item])
            repository.save_signals([signal], "2026-07-08")
            repository.save_trends([trend], "2026-07-08")
            repository.save_report("2026-07-08", "report.md", False)

            report_count = connection.execute("SELECT COUNT(*) AS count FROM reports").fetchone()["count"]
            trend_count = connection.execute("SELECT COUNT(*) AS count FROM trends").fetchone()["count"]

            self.assertEqual(report_count, 1)
            self.assertEqual(trend_count, 1)
            connection.close()


if __name__ == "__main__":
    unittest.main()

