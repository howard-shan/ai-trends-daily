"""Scoring for demand signals and trends."""

from __future__ import annotations

from ai_trends_daily.models import RawItem, Signal, Trend


DEMAND_TERMS: tuple[str, ...] = (
    "need",
    "want",
    "wish",
    "looking for",
    "how do i",
    "how to",
    "problem",
    "pain",
    "frustrating",
    "feature request",
    "support",
    "需求",
    "需要",
    "想要",
    "痛点",
    "问题",
    "怎么",
)

AI_TERMS: tuple[str, ...] = (
    "ai",
    "llm",
    "agent",
    "openai",
    "chatgpt",
    "claude",
    "gemini",
    "copilot",
    "automation",
    "人工智能",
    "大模型",
    "智能体",
    "自动化",
)


def score_signal(item: RawItem) -> float:
    text = f"{item.title} {item.content}".lower()
    score = 0.2
    score += min(sum(0.12 for term in AI_TERMS if term in text), 0.36)
    score += min(sum(0.14 for term in DEMAND_TERMS if term in text), 0.42)

    comments = item.metadata.get("comments") or item.metadata.get("num_comments") or 0
    points = item.metadata.get("points") or item.metadata.get("score") or 0
    if isinstance(comments, int):
        score += min(comments / 100, 0.15)
    if isinstance(points, int):
        score += min(points / 300, 0.12)
    return round(min(score, 1.0), 3)


def score_trend(signals: tuple[Signal, ...]) -> float:
    if not signals:
        return 0.0
    average_signal_score = sum(signal.score for signal in signals) / len(signals)
    source_diversity = len({signal.source for signal in signals})
    volume_boost = min(len(signals) * 0.06, 0.3)
    diversity_boost = min(source_diversity * 0.05, 0.2)
    return round(min(average_signal_score + volume_boost + diversity_boost, 1.0), 3)

