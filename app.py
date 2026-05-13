from __future__ import annotations

from typing import Any

import streamlit as st

from modules.analyzer import analyze_source
from modules.config import AppConfig, DEEPSEEK_API_KEY_ENV, LLMConfig
from modules.extractor import extract_information
from modules.llm_client import LLMClient, LLMClientError
from modules.quality_checker import check_report_quality
from modules.report_generator import generate_report
from modules.storage import list_reports, read_report, save_report
from modules.text_cleaner import clean_text, preview_text
from modules.web_fetcher import WebFetchError, fetch_url


st.set_page_config(
    page_title="InsightFlow",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="expanded",
)


def build_sidebar_config() -> tuple[LLMConfig, dict[str, Any]]:
    defaults = AppConfig.from_env()
    env_api_key = defaults.llm.api_key

    with st.sidebar:
        st.header("配置")
        st.subheader("API 配置")
        api_key_input = st.text_input(
            "DeepSeek API Key",
            value=env_api_key,
            type="password",
            help=f"默认读取 {DEEPSEEK_API_KEY_ENV}；此处输入会临时覆盖环境变量。",
        )
        base_url = st.text_input(
            "Base URL",
            value=defaults.llm.base_url,
            help="OpenAI SDK 兼容接口地址，可通过 DEEPSEEK_BASE_URL 配置。",
        )
        model = st.text_input(
            "模型名称",
            value=defaults.llm.model,
            help="例如 deepseek-chat，可通过 DEEPSEEK_MODEL 配置。",
        )
        temperature = st.slider(
            "Temperature",
            min_value=0.0,
            max_value=1.0,
            value=defaults.llm.temperature,
            step=0.05,
        )
        max_tokens = st.number_input(
            "最大输出 Token",
            min_value=512,
            max_value=16000,
            value=defaults.llm.max_tokens,
            step=256,
        )

        st.subheader("分析配置")
        analysis_type = st.selectbox(
            "分析类型",
            ["产品分析", "竞品分析", "公司资料分析", "行业资料分析", "通用资料分析"],
            index=4,
        )
        report_depth = st.selectbox("报告深度", ["简要", "标准", "深度"], index=1)
        enable_quality_check = st.toggle("启用质量检查", value=True)

        st.subheader("历史报告")
        reports = list_reports()
        if reports:
            report_labels = [
                f"{item['created_at']} · {item['title']}" for item in reports
            ]
            selected_index = st.selectbox(
                "已保存报告",
                range(len(reports)),
                format_func=lambda idx: report_labels[idx],
            )
            if st.button("加载历史报告", use_container_width=True):
                selected_report = reports[selected_index]
                st.session_state["history_report"] = read_report(
                    selected_report["path"]
                )
                st.session_state["history_report_title"] = selected_report["title"]
        else:
            st.caption("暂无历史报告。")

    llm_config = LLMConfig(
        api_key=api_key_input.strip(),
        base_url=base_url.strip(),
        model=model.strip(),
        temperature=float(temperature),
        max_tokens=int(max_tokens),
    )
    analysis_config = {
        "analysis_type": analysis_type,
        "report_depth": report_depth,
        "enable_quality_check": enable_quality_check,
    }
    return llm_config, analysis_config


def run_pipeline(
    *,
    source_text: str,
    source_meta: dict[str, Any],
    llm_config: LLMConfig,
    analysis_type: str,
    report_depth: str,
    enable_quality_check: bool,
) -> dict[str, Any]:
    cleaned_text = clean_text(source_text)
    if not cleaned_text:
        raise ValueError("清洗后的文本为空，请提供更完整的资料。")

    client = LLMClient(llm_config)

    progress = st.progress(0, text="正在抽取结构化信息...")
    extraction = extract_information(
        client=client,
        source_text=cleaned_text,
        source_meta=source_meta,
        analysis_type=analysis_type,
        report_depth=report_depth,
    )

    progress.progress(35, text="正在进行结构化分析...")
    analysis = analyze_source(
        client=client,
        source_text=cleaned_text,
        extraction=extraction,
        analysis_type=analysis_type,
        report_depth=report_depth,
    )

    progress.progress(70, text="正在生成 Markdown 报告...")
    report = generate_report(
        client=client,
        source_meta=source_meta,
        extraction=extraction,
        analysis=analysis,
        analysis_type=analysis_type,
        report_depth=report_depth,
    )

    quality_result: dict[str, Any] | None = None
    if enable_quality_check:
        progress.progress(90, text="正在执行质量检查...")
        quality_result = check_report_quality(
            client=client,
            report_markdown=report,
            extraction=extraction,
            analysis_type=analysis_type,
            report_depth=report_depth,
        )

    progress.progress(100, text="分析完成。")
    progress.empty()

    return {
        "cleaned_text": cleaned_text,
        "source_meta": source_meta,
        "extraction": extraction,
        "analysis": analysis,
        "report": report,
        "quality_result": quality_result,
        "analysis_type": analysis_type,
        "report_depth": report_depth,
    }


def render_source_preview(title: str, description: str, text: str) -> None:
    st.subheader("资料预览")
    if title:
        st.markdown(f"**标题：** {title}")
    if description:
        st.markdown(f"**摘要：** {description}")
    st.text_area("正文预览", value=preview_text(text), height=220, disabled=True)


def render_result(result: dict[str, Any]) -> None:
    st.divider()
    st.subheader("结构化分析报告")
    st.markdown(result["report"])

    quality = result.get("quality_result")
    if quality:
        with st.expander("质量检查结果", expanded=True):
            score = quality.get("score")
            passed = quality.get("passed")
            if score is not None:
                st.metric("质量评分", score)
            if passed is not None:
                st.write("是否通过：", "通过" if passed else "需复核")

            issues = quality.get("issues") or []
            suggestions = quality.get("suggestions") or []
            missing_sections = quality.get("missing_sections") or []
            if issues:
                st.markdown("**发现的问题**")
                for issue in issues:
                    st.write(f"- {issue}")
            if missing_sections:
                st.markdown("**可能缺失的部分**")
                for item in missing_sections:
                    st.write(f"- {item}")
            if suggestions:
                st.markdown("**改进建议**")
                for suggestion in suggestions:
                    st.write(f"- {suggestion}")

            raw_quality = quality.get("raw_response")
            if raw_quality and not isinstance(raw_quality, dict):
                st.code(raw_quality, language="markdown")

    col1, col2 = st.columns([1, 1])
    with col1:
        st.download_button(
            "下载 Markdown 报告",
            data=result["report"],
            file_name="insightflow_report.md",
            mime="text/markdown",
            use_container_width=True,
        )
    with col2:
        if st.button("保存到历史报告", use_container_width=True):
            saved_path = save_report(
                report_markdown=result["report"],
                metadata={
                    "title": result["source_meta"].get("title") or "InsightFlow 报告",
                    "url": result["source_meta"].get("url", ""),
                    "analysis_type": result["analysis_type"],
                    "report_depth": result["report_depth"],
                },
                quality_result=result.get("quality_result"),
            )
            st.success(f"已保存：{saved_path}")

    with st.expander("复制 Markdown 原文"):
        st.code(result["report"], language="markdown")

    with st.expander("信息抽取 JSON"):
        st.json(result["extraction"])

    with st.expander("结构化分析 JSON"):
        st.json(result["analysis"])


def render_history_report() -> None:
    history_report = st.session_state.get("history_report")
    if not history_report:
        return

    with st.expander(
        f"已加载历史报告：{st.session_state.get('history_report_title', '')}",
        expanded=False,
    ):
        st.markdown(history_report)


def main() -> None:
    llm_config, analysis_config = build_sidebar_config()

    st.title("InsightFlow：AI 公开资料结构化分析助手")
    st.caption("输入 URL 或粘贴公开资料，自动生成结构化分析报告。")

    render_history_report()

    tab_url, tab_text = st.tabs(["URL 分析", "文本粘贴分析"])

    with tab_url:
        url = st.text_input("输入公开网页 URL", placeholder="https://example.com")
        if st.button("抓取并分析", type="primary", use_container_width=True):
            if not url.strip():
                st.warning("URL 不能为空。")
            elif not llm_config.api_key:
                st.error("请先在侧边栏填写 DeepSeek API Key。")
            else:
                try:
                    with st.spinner("正在抓取网页..."):
                        fetched = fetch_url(url.strip())
                    render_source_preview(
                        fetched.title,
                        fetched.description,
                        fetched.text,
                    )
                    source_meta = {
                        "input_type": "url",
                        "url": fetched.url,
                        "title": fetched.title,
                        "description": fetched.description,
                    }
                    result = run_pipeline(
                        source_text=fetched.text,
                        source_meta=source_meta,
                        llm_config=llm_config,
                        **analysis_config,
                    )
                    st.session_state["last_result"] = result
                except WebFetchError as exc:
                    st.error("网页抓取失败，你可以切换到手动粘贴模式继续分析。")
                    st.caption(f"失败原因：{exc}")
                except (LLMClientError, ValueError) as exc:
                    st.error(str(exc))
                except Exception as exc:
                    st.error("分析流程执行失败，请检查输入内容和模型配置。")
                    st.caption(f"失败原因：{exc}")

    with tab_text:
        pasted_text = st.text_area(
            "粘贴公开资料文本",
            height=320,
            placeholder="粘贴产品介绍、公司资料、竞品页面、行业文章等公开资料...",
        )
        if st.button("分析文本", type="primary", use_container_width=True):
            if not pasted_text.strip():
                st.warning("文本不能为空。")
            elif not llm_config.api_key:
                st.error("请先在侧边栏填写 DeepSeek API Key。")
            else:
                cleaned = clean_text(pasted_text)
                render_source_preview("手动粘贴资料", "", cleaned)
                source_meta = {
                    "input_type": "text",
                    "url": "",
                    "title": "手动粘贴资料",
                    "description": "",
                }
                try:
                    result = run_pipeline(
                        source_text=cleaned,
                        source_meta=source_meta,
                        llm_config=llm_config,
                        **analysis_config,
                    )
                    st.session_state["last_result"] = result
                except (LLMClientError, ValueError) as exc:
                    st.error(str(exc))
                except Exception as exc:
                    st.error("分析流程执行失败，请检查输入内容和模型配置。")
                    st.caption(f"失败原因：{exc}")

    cached_result = st.session_state.get("last_result")
    if cached_result:
        render_result(cached_result)


if __name__ == "__main__":
    main()
