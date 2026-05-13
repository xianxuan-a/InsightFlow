from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - dependency is declared in requirements
    load_dotenv = None


if load_dotenv:
    load_dotenv()


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEEPSEEK_API_KEY_ENV = "DEEPSEEK_API_KEY"
DEFAULT_REPORTS_DIR = PROJECT_ROOT / "data" / "reports"
DEFAULT_SOURCE_MAX_CHARS = 30000


def _float_from_env(name: str, default: float) -> float:
    raw_value = os.getenv(name)
    if raw_value is None:
        return default
    try:
        return float(raw_value)
    except ValueError:
        return default


def _int_from_env(name: str, default: int) -> int:
    raw_value = os.getenv(name)
    if raw_value is None:
        return default
    try:
        return int(raw_value)
    except ValueError:
        return default


@dataclass(frozen=True)
class LLMConfig:
    api_key: str
    base_url: str
    model: str
    temperature: float
    max_tokens: int


@dataclass(frozen=True)
class AppConfig:
    llm: LLMConfig
    reports_dir: Path
    source_max_chars: int = DEFAULT_SOURCE_MAX_CHARS

    @classmethod
    def from_env(cls) -> "AppConfig":
        reports_dir = Path(os.getenv("INSIGHTFLOW_REPORTS_DIR", str(DEFAULT_REPORTS_DIR)))
        if not reports_dir.is_absolute():
            reports_dir = PROJECT_ROOT / reports_dir

        llm_config = LLMConfig(
            api_key=os.getenv(DEEPSEEK_API_KEY_ENV, ""),
            base_url=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
            model=os.getenv("DEEPSEEK_MODEL", "deepseek-chat"),
            temperature=_float_from_env("DEEPSEEK_TEMPERATURE", 0.2),
            max_tokens=_int_from_env("DEEPSEEK_MAX_TOKENS", 3000),
        )
        return cls(llm=llm_config, reports_dir=reports_dir)
