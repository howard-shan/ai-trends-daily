"""Prompts for Chinese report refinement."""

from __future__ import annotations

from ai_trends_daily.models import Trend


def build_daily_summary_prompt(report_date: str, trends: list[Trend]) -> str:
    trend_lines: list[str] = []
    for trend in trends[:10]:
        evidence_titles = "；".join(signal.title for signal in trend.signals[:3])
        trend_lines.append(
            f"- {trend.title} | category={trend.category.value} | score={trend.score:.2f} | "
            f"keywords={','.join(trend.keywords)} | evidence={evidence_titles}"
        )
    trends_text = "\n".join(trend_lines) or "无趋势"
    return (
        "你是一个面向创业者和产品负责人的中文 AI 真实需求趋势分析师。\n"
        "请基于下面的趋势，写一段简洁的“今日摘要”，不要编造来源，不要输出 Markdown 标题。\n"
        "要求：中文，3-5 个要点，强调真实需求、痛点和产品机会。\n\n"
        f"日期：{report_date}\n"
        f"趋势：\n{trends_text}"
    )

