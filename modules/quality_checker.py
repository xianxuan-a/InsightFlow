from __future__ import annotations

from typing import Any

from modules.llm_client import LLMClient
from modules.utils import parse_json_response, render_prompt, to_pretty_json


QUALITY_SYSTEM = (
    "你是分析报告质量审校员。"
    "你只检查报告质量，不重写完整报告。输出必须是 JSON。"
)


def check_report_quality(
    *,
    client: LLMClient,
    report_markdown: str,
    extraction: dict[str, Any],
    analysis_type: str,
    report_depth: str,
) -> dict[str, Any]:
    user_prompt = render_prompt(
        "quality_check_prompt.md",
        report_markdown=report_markdown,
        extraction_json=to_pretty_json(extraction),
        analysis_type=analysis_type,
        report_depth=report_depth,
    )
    response_text = client.chat(system=QUALITY_SYSTEM, user=user_prompt)
    result = parse_json_response(response_text)
    result.setdefault("_raw_model_response", response_text)
    return result
