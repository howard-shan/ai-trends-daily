"""Email sending via SMTP."""

from __future__ import annotations

import smtplib
from email.message import EmailMessage
from pathlib import Path

from ai_trends_daily.config import Settings
from ai_trends_daily.exceptions import NotificationError


class EmailNotifier:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def send_report(self, *, subject: str, markdown: str, attachment_path: Path) -> None:
        self._settings.validate_email()

        message = EmailMessage()
        message["Subject"] = subject
        message["From"] = self._settings.email_from or ""
        message["To"] = self._settings.email_to
        message.set_content(markdown)

        message.add_attachment(
            attachment_path.read_bytes(),
            maintype="text",
            subtype="markdown",
            filename=attachment_path.name,
        )

        try:
            with smtplib.SMTP(self._settings.smtp_host, self._settings.smtp_port, timeout=30) as smtp:
                smtp.starttls()
                smtp.login(self._settings.smtp_username or "", self._settings.smtp_password or "")
                smtp.send_message(message)
        except (OSError, smtplib.SMTPException) as exc:
            raise NotificationError(f"Failed to send email: {exc}") from exc

