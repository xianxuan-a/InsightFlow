from __future__ import annotations

from typing import Any

from modules.llm_client import LLMClient
from modules.utils import parse_json_response, render_prompt


EXTRACTION_SYSTEM = (
    "你是一个严谨的公开资料信息抽取引擎。"
    "只基于输入资料抽取事实，不编造资料中不存在的信息。"
)


def extract_information(
    *,
    client: LLMClient,
    source_text: str,
    source_meta: dict[str, Any],
    analysis_type: str,
    report_depth: str,
) -> dict[str, Any]:
    user_prompt = render_prompt(
        "extraction_prompt.md",
        source_text=source_text,
        source_meta=source_meta,
        analysis_type=analysis_type,
        report_depth=report_depth,
    )
    response_text = client.chat(system=EXTRACTION_SYSTEM, user=user_prompt)
    result = parse_json_response(response_text)
    result.setdefault("_raw_model_response", response_text)
    return result
