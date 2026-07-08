"""Command-line interface for the daily report agent."""

from __future__ import annotations

import argparse
import sys

from ai_trends_daily.config import Settings
from ai_trends_daily.logging_config import configure_logging
from ai_trends_daily.scheduler import run_daily
from ai_trends_daily.storage import connect, init_db


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ai-trends-daily")
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_parser = subparsers.add_parser("init-db", help="Initialize the SQLite database")
    init_parser.set_defaults(handler=_handle_init_db)

    run_parser = subparsers.add_parser("run", help="Generate the daily report")
    run_parser.add_argument("--no-email", action="store_true", help="Generate the report without sending email")
    run_parser.set_defaults(handler=_handle_run)
    return parser


def _handle_init_db(_args: argparse.Namespace, settings: Settings) -> int:
    connection = connect(settings.sqlite_path)
    init_db(connection)
    connection.close()
    print(f"SQLite initialized: {settings.sqlite_path}")
    return 0


def _handle_run(args: argparse.Namespace, settings: Settings) -> int:
    result = run_daily(settings, send_email=not args.no_email)
    print(f"Report generated: {result.file_path}")
    print(f"Email sent: {'yes' if result.sent_email else 'no'}")
    return 0


def main(argv: list[str] | None = None) -> int:
    settings = Settings.from_env()
    configure_logging(settings.log_level, settings.log_file)
    parser = _build_parser()
    args = parser.parse_args(argv)
    return int(args.handler(args, settings))


if __name__ == "__main__":
    sys.exit(main())

