from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup


DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0 Safari/537.36 InsightFlow/1.0"
    )
}


class WebFetchError(Exception):
    """Raised when a URL cannot be fetched or parsed."""


@dataclass(frozen=True)
class FetchResult:
    url: str
    title: str
    description: str
    text: str


def validate_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise WebFetchError("请输入有效的 http 或 https URL。")


def fetch_url(url: str, timeout: int = 15) -> FetchResult:
    validate_url(url)
    try:
        response = requests.get(
            url,
            headers=DEFAULT_HEADERS,
            timeout=timeout,
            allow_redirects=True,
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        raise WebFetchError(str(exc)) from exc

    content_type = response.headers.get("content-type", "")
    if content_type and "text/html" not in content_type and "application/xhtml" not in content_type:
        raise WebFetchError(f"响应不是 HTML 页面：{content_type or '未知内容类型'}")

    result = parse_html(response.text, response.url)
    if not result.text:
        raise WebFetchError("未能从网页中提取到有效正文。")
    return result


def parse_html(html: str, url: str) -> FetchResult:
    soup = BeautifulSoup(html, "html.parser")

    for tag in soup(["script", "style", "noscript", "svg", "canvas", "iframe"]):
        tag.decompose()
    for tag in soup(["nav", "footer", "header", "aside", "form"]):
        tag.decompose()

    title = ""
    if soup.title and soup.title.string:
        title = soup.title.string.strip()

    description = ""
    meta_description = soup.find("meta", attrs={"name": "description"})
    if meta_description and meta_description.get("content"):
        description = meta_description["content"].strip()
    if not description:
        og_description = soup.find("meta", attrs={"property": "og:description"})
        if og_description and og_description.get("content"):
            description = og_description["content"].strip()

    root = soup.find("article") or soup.find("main") or soup.body or soup
    text_blocks: list[str] = []
    for node in root.find_all(["h1", "h2", "h3", "p", "li"]):
        text = " ".join(node.get_text(" ", strip=True).split())
        if len(text) >= 8:
            text_blocks.append(text)

    if not text_blocks:
        fallback_text = root.get_text("\n", strip=True)
        text_blocks = [line.strip() for line in fallback_text.splitlines() if len(line.strip()) >= 8]

    seen: set[str] = set()
    deduped_blocks: list[str] = []
    for block in text_blocks:
        normalized = block.lower()
        if normalized in seen:
            continue
        seen.add(normalized)
        deduped_blocks.append(block)

    text = "\n\n".join(deduped_blocks)
    return FetchResult(
        url=url,
        title=title,
        description=description,
        text=text,
    )
