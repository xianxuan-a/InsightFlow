from __future__ import annotations

from typing import Any

from modules.config import LLMConfig

try:
    from openai import OpenAI
except ImportError:  # pragma: no cover - dependency is declared in requirements
    OpenAI = None


class LLMClientError(Exception):
    """Raised when model configuration or API calls fail."""


class LLMClient:
    def __init__(self, config: LLMConfig) -> None:
        self.config = config
        if not self.config.api_key:
            raise LLMClientError("DeepSeek API Key 不能为空。")
        if not self.config.base_url:
            raise LLMClientError("Base URL 不能为空。")
        if not self.config.model:
            raise LLMClientError("模型名称不能为空。")
        if OpenAI is None:
            raise LLMClientError("未安装 openai 依赖，请先执行 pip install -r requirements.txt。")

        self._client = OpenAI(
            api_key=self.config.api_key,
            base_url=self.config.base_url,
        )

    def chat(self, *, system: str, user: str) -> str:
        messages: list[dict[str, str]] = [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ]
        try:
            response: Any = self._client.chat.completions.create(
                model=self.config.model,
                messages=messages,
                temperature=self.config.temperature,
                max_tokens=self.config.max_tokens,
            )
        except Exception as exc:
            raise LLMClientError(f"模型调用失败：{exc}") from exc

        content = response.choices[0].message.content
        if not content:
            raise LLMClientError("模型返回为空。")
        return content.strip()
