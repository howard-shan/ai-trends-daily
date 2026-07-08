from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ai_trends_daily.config import Settings
from ai_trends_daily.notifier import EmailNotifier


class EmailNotifierTest(unittest.TestCase):
    def test_sends_markdown_attachment(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "report.md"
            path.write_text("# report", encoding="utf-8")
            settings = Settings(
                smtp_username="sender@gmail.com",
                smtp_password="app-password",
                email_from="sender@gmail.com",
                email_to="target@example.com",
            )

            with patch("smtplib.SMTP") as smtp_cls:
                EmailNotifier(settings).send_report(
                    subject="Daily",
                    markdown="# report",
                    attachment_path=path,
                )

            smtp = smtp_cls.return_value.__enter__.return_value
            smtp.starttls.assert_called_once()
            smtp.login.assert_called_once_with("sender@gmail.com", "app-password")
            smtp.send_message.assert_called_once()


if __name__ == "__main__":
    unittest.main()

