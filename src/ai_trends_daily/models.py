"""Typed domain models used across the pipeline."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any


class DemandCategory(str, Enum):
    DEVELOPER = "developer"
    BUSINESS = "business"
    PRODUCTIVITY = "productivity"
    CREATOR = "creator"
    RESEARCH = "research"
    OTHER = "other"


@dataclass(frozen=True, slots=True)
class RawItem:
    source: str
    external_id: str
    title: str
    url: str
    content: str
    author: str | None = None
    published_at: datetime | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class Signal:
    source: str
    external_id: str
    title: str
    evidence: str
    url: str
    category: DemandCategory
    keywords: tuple[str, ...]
    score: float
    published_at: datetime | None = None


@dataclass(frozen=True, slots=True)
class Trend:
    title: str
    summary: str
    category: DemandCategory
    keywords: tuple[str, ...]
    score: float
    signals: tuple[Signal, ...]


@dataclass(frozen=True, slots=True)
class ReportResult:
    report_date: str
    markdown: str
    file_path: str
    sent_email: bool

