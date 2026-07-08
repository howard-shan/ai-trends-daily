from __future__ import annotations

import os
import unittest
from unittest.mock import patch

from ai_trends_daily.config import Settings
from ai_trends_daily.exceptions import ConfigurationError


class SettingsTest(unittest.TestCase):
    def test_defaults_from_env(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            settings = Settings.from_env()

        self.assertEqual(settings.email_to, "shanwenhao668@gmail.com")
        self.assertEqual(settings.timezone, "Asia/Shanghai")
        self.assertEqual(settings.daily_run_time, "08:00")

    def test_invalid_integer_raises(self) -> None:
        with patch.dict(os.environ, {"SMTP_PORT": "bad"}, clear=True):
            with self.assertRaises(ConfigurationError):
                Settings.from_env()


if __name__ == "__main__":
    unittest.main()

