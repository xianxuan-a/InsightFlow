from __future__ import annotations

from typing import Any

from modules.llm_client import LLMClient
from modules.utils import render_prompt, to_pretty_json


REPORT_SYSTEM = (
    "你是专业的中文 Markdown 分析报告写作者。"
    "你需要输出结构清晰、可执行、便于业务人员阅读的报告。"
)


def generate_report(
    *,
    client: LLMClient,
    source_meta: dict[str, Any],
    extraction: dict[str, Any],
    analysis: dict[str, Any],
    analysis_type: str,
    report_depth: str,
) -> str:
    user_prompt = render_prompt(
        "report_prompt.md",
        source_meta=source_meta,
        extraction_json=to_pretty_json(extraction),
        analysis_json=to_pretty_json(analysis),
        analysis_type=analysis_type,
        report_depth=report_depth,
    )
    report = client.chat(system=REPORT_SYSTEM, user=user_prompt)
    return report.strip()
