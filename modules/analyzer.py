from __future__ import annotations

from typing import Any

from modules.llm_client import LLMClient
from modules.utils import parse_json_response, render_prompt, to_pretty_json


ANALYSIS_SYSTEM = (
    "你是资深商业分析和产品研究顾问。"
    "你的分析必须基于已抽取信息和原文证据，区分事实、推断和建议。"
)


def analyze_source(
    *,
    client: LLMClient,
    source_text: str,
    extraction: dict[str, Any],
    analysis_type: str,
    report_depth: str,
) -> dict[str, Any]:
    user_prompt = render_prompt(
        "analysis_prompt.md",
        source_text=source_text,
        extraction_json=to_pretty_json(extraction),
        analysis_type=analysis_type,
        report_depth=report_depth,
    )
    response_text = client.chat(system=ANALYSIS_SYSTEM, user=user_prompt)
    result = parse_json_response(response_text)
    result.setdefault("_raw_model_response", response_text)
    return result
