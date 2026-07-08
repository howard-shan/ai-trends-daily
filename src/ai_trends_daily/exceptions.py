"""Custom exceptions for the daily report agent."""


class AiTrendsDailyError(Exception):
    """Base exception for expected application errors."""


class ConfigurationError(AiTrendsDailyError):
    """Raised when required runtime configuration is missing or invalid."""


class CollectorError(AiTrendsDailyError):
    """Raised when a data collector fails."""


class LlmError(AiTrendsDailyError):
    """Raised when an LLM request fails."""


class StorageError(AiTrendsDailyError):
    """Raised when SQLite operations fail."""


class NotificationError(AiTrendsDailyError):
    """Raised when sending a notification fails."""

