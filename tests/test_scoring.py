from __future__ import annotations

import unittest

from ai_trends_daily.models import DemandCategory, RawItem
from ai_trends_daily.pipeline import extract_signals, score_signal


class ScoringTest(unittest.TestCase):
    def test_extracts_ai_demand_signal(self) -> None:
        item = RawItem(
            source="github",
            external_id="1",
            title="Feature request: OpenAI agent SDK support",
            url="https://example.com",
            content="We need better API support for deploying AI agents.",
            metadata={"comments": 20},
        )

        signals = extract_signals([item])

        self.assertEqual(len(signals), 1)
        self.assertEqual(signals[0].category, DemandCategory.DEVELOPER)
        self.assertGreater(score_signal(item), 0.35)


if __name__ == "__main__":
    unittest.main()

