from __future__ import annotations

import unittest

from ai_trends_daily.models import DemandCategory, Signal, Trend
from ai_trends_daily.report import build_markdown_report


class MarkdownReportTest(unittest.TestCase):
    def test_builds_chinese_markdown_report(self) -> None:
        signal = Signal(
            source="hn",
            external_id="1",
            title="Need AI email automation",
            evidence="I need AI to summarize emails.",
            url="https://example.com",
            category=DemandCategory.PRODUCTIVITY,
            keywords=("email", "automation"),
            score=0.8,
        )
        trend = Trend(
            title="email 相关真实需求",
            summary="邮件自动化需求集中出现。",
            category=DemandCategory.PRODUCTIVITY,
            keywords=("email", "automation"),
            score=0.9,
            signals=(signal,),
        )

        markdown = build_markdown_report(report_date="2026-07-08", trends=[trend])

        self.assertIn("# AI 真实需求趋势日报 - 2026-07-08", markdown)
        self.assertIn("个人效率需求", markdown)
        self.assertIn("Need AI email automation", markdown)


if __name__ == "__main__":
    unittest.main()

