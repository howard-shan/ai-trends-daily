"""Markdown report generation."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from ai_trends_daily.models import Trend


CATEGORY_LABELS = {
    "developer": "开发者需求",
    "business": "企业/业务需求",
    "productivity": "个人效率需求",
    "creator": "内容创作需求",
    "research": "研究需求",
    "other": "其他需求",
}


def _trend_delta(trend: Trend, previous_scores: dict[str, float]) -> str:
    previous = previous_scores.get(trend.title)
    if previous is None:
        return "新出现"
    delta = trend.score - previous
    if delta > 0.05:
        return f"升温 +{delta:.2f}"
    if delta < -0.05:
        return f"降温 {delta:.2f}"
    return "基本持平"


def build_markdown_report(
    *,
    report_date: str,
    trends: list[Trend],
    previous_scores: dict[str, float] | None = None,
    source_count: int = 0,
    llm_summary: str | None = None,
) -> str:
    previous_scores = previous_scores or {}
    lines: list[str] = [
        f"# AI 真实需求趋势日报 - {report_date}",
        "",
        "## 今日摘要",
    ]
    if llm_summary:
        lines.extend([llm_summary.strip(), ""])
    else:
        lines.extend(
            [
                f"今日共处理 {source_count} 条候选内容，识别出 {sum(len(t.signals) for t in trends)} 条真实需求信号，形成 {len(trends)} 个趋势。",
                "",
            ]
        )

    lines.append("## Top 需求趋势")
    if not trends:
        lines.extend(["暂无足够高质量的真实需求信号。", ""])
    for index, trend in enumerate(trends, start=1):
        label = CATEGORY_LABELS.get(trend.category.value, trend.category.value)
        lines.extend(
            [
                f"### {index}. {trend.title}",
                f"- 分类：{label}",
                f"- 强度：{trend.score:.2f}",
                f"- 变化：{_trend_delta(trend, previous_scores)}",
                f"- 关键词：{', '.join(trend.keywords) if trend.keywords else '无'}",
                f"- 摘要：{trend.summary}",
                "- 证据：",
            ]
        )
        for signal in trend.signals[:3]:
            evidence = signal.evidence.replace("\n", " ").strip()
            if len(evidence) > 180:
                evidence = f"{evidence[:177]}..."
            lines.append(f"  - [{signal.source}] [{signal.title}]({signal.url})：{evidence}")
        lines.append("")

    lines.extend(
        [
            "## 值得关注的产品机会",
            *[
                f"- 围绕「{trend.title.replace(' 相关真实需求', '')}」验证更具体的工作流、付费意愿和现有替代方案。"
                for trend in trends[:5]
            ],
            "",
            "## 数据来源与风险",
            "- 数据来源包括 Hacker News、GitHub、Reddit 和内置 RSS 源。",
            "- Reddit 在未配置 API 凭据时使用公开 JSON 端点，可能受限或不稳定。",
            "- 第一版聚类和评分偏保守，适合发现候选趋势，不应直接作为投资或产品决策依据。",
            "",
            f"_Generated at {datetime.now().isoformat(timespec='seconds')}_",
            "",
        ]
    )
    return "\n".join(lines)


def save_markdown_report(output_dir: Path, report_date: str, markdown: str) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    file_path = output_dir / f"ai-trends-daily-{report_date}.md"
    file_path.write_text(markdown, encoding="utf-8")
    return file_path

