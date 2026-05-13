from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

from modules.config import AppConfig
from modules.utils import ensure_directory, safe_filename


def _reports_dir() -> Path:
    return ensure_directory(AppConfig.from_env().reports_dir)


def save_report(
    *,
    report_markdown: str,
    metadata: dict[str, Any],
    quality_result: dict[str, Any] | None,
) -> Path:
    reports_dir = _reports_dir()
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    title = metadata.get("title") or "InsightFlow 报告"
    filename = f"{timestamp}_{safe_filename(title)}.md"
    path = reports_dir / filename

    front_matter = {
        "created_at": created_at,
        "metadata": metadata,
        "quality_result": quality_result,
    }
    content = (
        "<!-- insightflow_meta\n"
        + json.dumps(front_matter, ensure_ascii=False, indent=2)
        + "\n-->\n\n"
        + report_markdown.strip()
        + "\n"
    )
    path.write_text(content, encoding="utf-8")
    return path


def list_reports() -> list[dict[str, Any]]:
    reports_dir = _reports_dir()
    reports: list[dict[str, Any]] = []
    for path in sorted(reports_dir.glob("*.md"), key=lambda item: item.stat().st_mtime, reverse=True):
        title = path.stem
        created_at = datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d %H:%M")
        metadata = _read_metadata(path)
        if metadata:
            title = metadata.get("metadata", {}).get("title") or title
            created_at = metadata.get("created_at", created_at)
        reports.append(
            {
                "title": title,
                "created_at": created_at,
                "path": path,
            }
        )
    return reports


def read_report(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _read_metadata(path: Path) -> dict[str, Any] | None:
    try:
        content = path.read_text(encoding="utf-8")
    except OSError:
        return None

    if not content.startswith("<!-- insightflow_meta"):
        return None

    end_marker = "\n-->"
    end_index = content.find(end_marker)
    if end_index == -1:
        return None

    raw_json = content[len("<!-- insightflow_meta") : end_index].strip()
    try:
        return json.loads(raw_json)
    except json.JSONDecodeError:
        return None
