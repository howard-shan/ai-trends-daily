"""Simple trend clustering by category and leading keywords."""

from __future__ import annotations

from collections import defaultdict

from ai_trends_daily.models import DemandCategory, Signal, Trend

from .scoring import score_trend


def _cluster_key(signal: Signal) -> tuple[DemandCategory, str]:
    primary_keyword = signal.keywords[0] if signal.keywords else signal.category.value
    return signal.category, primary_keyword


def cluster_signals(signals: list[Signal], *, max_trends: int = 10) -> list[Trend]:
    groups: dict[tuple[DemandCategory, str], list[Signal]] = defaultdict(list)
    for signal in signals:
        groups[_cluster_key(signal)].append(signal)

    trends: list[Trend] = []
    for (category, keyword), grouped_signals in groups.items():
        sorted_signals = tuple(sorted(grouped_signals, key=lambda item: item.score, reverse=True))
        keyword_pool: list[str] = []
        for signal in sorted_signals:
            keyword_pool.extend(signal.keywords[:3])
        unique_keywords = tuple(dict.fromkeys(keyword_pool))[:8]
        title = f"{keyword} 相关真实需求"
        summary = f"来自 {len(sorted_signals)} 条信号，集中在 {category.value} 场景。"
        trends.append(
            Trend(
                title=title,
                summary=summary,
                category=category,
                keywords=unique_keywords,
                score=score_trend(sorted_signals),
                signals=sorted_signals,
            )
        )

    return sorted(trends, key=lambda trend: trend.score, reverse=True)[:max_trends]

