"""Convert raw items into real-demand signals."""

from __future__ import annotations

import re
from collections import Counter

from ai_trends_daily.models import DemandCategory, RawItem, Signal

from .scoring import AI_TERMS, DEMAND_TERMS, score_signal


CATEGORY_TERMS: dict[DemandCategory, tuple[str, ...]] = {
    DemandCategory.DEVELOPER: (
        "api",
        "sdk",
        "github",
        "code",
        "developer",
        "debug",
        "deploy",
        "coding",
        "开发",
        "代码",
    ),
    DemandCategory.BUSINESS: (
        "enterprise",
        "sales",
        "crm",
        "customer",
        "workflow",
        "business",
        "团队",
        "企业",
        "业务",
        "客户",
    ),
    DemandCategory.PRODUCTIVITY: (
        "email",
        "calendar",
        "notes",
        "document",
        "meeting",
        "automation",
        "效率",
        "邮件",
        "会议",
        "文档",
    ),
    DemandCategory.CREATOR: (
        "video",
        "image",
        "audio",
        "writing",
        "content",
        "creator",
        "design",
        "内容",
        "视频",
        "图片",
        "写作",
    ),
    DemandCategory.RESEARCH: (
        "paper",
        "research",
        "dataset",
        "benchmark",
        "eval",
        "science",
        "研究",
        "论文",
        "数据集",
    ),
}

STOPWORDS = {
    "the",
    "and",
    "for",
    "with",
    "that",
    "this",
    "from",
    "have",
    "what",
    "when",
    "where",
    "how",
    "why",
    "into",
    "about",
    "using",
    "openai",
    "chatgpt",
}


def _category(text: str) -> DemandCategory:
    scores: Counter[DemandCategory] = Counter()
    lowered = text.lower()
    for category, terms in CATEGORY_TERMS.items():
        for term in terms:
            if term in lowered:
                scores[category] += 1
    if not scores:
        return DemandCategory.OTHER
    return scores.most_common(1)[0][0]


def _keywords(text: str, limit: int = 6) -> tuple[str, ...]:
    words = re.findall(r"[a-zA-Z][a-zA-Z0-9_-]{2,}|[\u4e00-\u9fff]{2,}", text.lower())
    counts = Counter(word for word in words if word not in STOPWORDS)
    return tuple(word for word, _count in counts.most_common(limit))


def _is_ai_related(text: str) -> bool:
    lowered = text.lower()
    return any(term in lowered for term in AI_TERMS)


def _looks_like_demand(text: str) -> bool:
    lowered = text.lower()
    return any(term in lowered for term in DEMAND_TERMS)


def extract_signals(items: list[RawItem], *, min_score: float = 0.35) -> list[Signal]:
    signals: list[Signal] = []
    for item in items:
        text = f"{item.title}\n{item.content}"
        score = score_signal(item)
        if not _is_ai_related(text):
            continue
        if score < min_score and not _looks_like_demand(text):
            continue
        signals.append(
            Signal(
                source=item.source,
                external_id=item.external_id,
                title=item.title,
                evidence=item.content[:800],
                url=item.url,
                category=_category(text),
                keywords=_keywords(text),
                score=score,
                published_at=item.published_at,
            )
        )
    return signals

