from __future__ import annotations

import re

from modules.config import DEFAULT_SOURCE_MAX_CHARS


ZERO_WIDTH_PATTERN = re.compile(r"[\u200b\u200c\u200d\ufeff]")
EXCESSIVE_NEWLINES_PATTERN = re.compile(r"\n{3,}")
INLINE_SPACE_PATTERN = re.compile(r"[ \t]{2,}")


def clean_text(text: str, max_chars: int = DEFAULT_SOURCE_MAX_CHARS) -> str:
    if not text:
        return ""

    cleaned = text.replace("\r\n", "\n").replace("\r", "\n")
    cleaned = cleaned.replace("\xa0", " ")
    cleaned = ZERO_WIDTH_PATTERN.sub("", cleaned)

    lines = []
    for line in cleaned.splitlines():
        compact_line = INLINE_SPACE_PATTERN.sub(" ", line).strip()
        lines.append(compact_line)

    cleaned = "\n".join(lines)
    cleaned = EXCESSIVE_NEWLINES_PATTERN.sub("\n\n", cleaned)
    cleaned = cleaned.strip()

    if len(cleaned) > max_chars:
        cleaned = cleaned[:max_chars].rstrip() + "\n\n[内容过长，已截断用于模型分析]"

    return cleaned


def preview_text(text: str, max_chars: int = 1600) -> str:
    cleaned = clean_text(text, max_chars=max_chars)
    return cleaned
