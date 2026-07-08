from __future__ import annotations

import unittest

from ai_trends_daily.models import RawItem
from ai_trends_daily.pipeline import dedupe_raw_items


class DedupeTest(unittest.TestCase):
    def test_dedupes_by_url_without_query(self) -> None:
        items = [
            RawItem("rss", "1", "A", "https://example.com/a?utm=1", "content"),
            RawItem("github", "2", "A copy", "https://example.com/a", "content"),
        ]

        self.assertEqual(len(dedupe_raw_items(items)), 1)


if __name__ == "__main__":
    unittest.main()

