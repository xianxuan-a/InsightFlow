# InsightFlow

InsightFlow 是一个基于 Streamlit 的 AI 公开资料结构化分析助手。它可以从 URL 抓取公开网页内容，或分析用户手动粘贴的资料文本，并通过 DeepSeek API 生成结构化 Markdown 分析报告。

## 功能

- URL 抓取：获取网页标题、meta description 和正文片段。
- 手动文本分析：适合网页反爬、内容不完整或已有资料的场景。
- 文本清洗：去除噪声、合并空白、限制输入长度。
- 信息抽取：用 LLM 提取对象、摘要、事实、数据、风险和机会。
- 结构化分析：按产品、竞品、公司、行业或通用资料输出分析结论。
- Markdown 报告：生成可复制、可下载、可保存的分析报告。
- 质量检查：可选地检查报告完整性、可执行性和潜在缺口。
- 历史保存：报告会保存到 `data/reports`。

## 快速开始

```bash
pip install -r requirements.txt
cp .env.example .env
streamlit run app.py
```

在 `.env` 中填入 DeepSeek API Key，也可以直接在侧边栏中输入。应用会优先读取 `DEEPSEEK_API_KEY`，侧边栏输入会作为当前会话的临时覆盖值。

## 配置项

| 变量 | 说明 | 默认值 |
| --- | --- | --- |
| `DEEPSEEK_API_KEY` | DeepSeek API Key | 空 |
| `DEEPSEEK_BASE_URL` | OpenAI SDK 兼容接口地址 | `https://api.deepseek.com` |
| `DEEPSEEK_MODEL` | 模型名称 | `deepseek-chat` |
| `DEEPSEEK_TEMPERATURE` | 生成温度 | `0.2` |
| `DEEPSEEK_MAX_TOKENS` | 最大输出 Token | `3000` |
| `INSIGHTFLOW_REPORTS_DIR` | 历史报告目录 | `data/reports` |

## 项目结构

```text
InsightFlow/
├── app.py
├── requirements.txt
├── README.md
├── .env.example
├── data/
│   └── reports/
├── modules/
│   ├── __init__.py
│   ├── config.py
│   ├── web_fetcher.py
│   ├── text_cleaner.py
│   ├── llm_client.py
│   ├── extractor.py
│   ├── analyzer.py
│   ├── report_generator.py
│   ├── quality_checker.py
│   ├── storage.py
│   └── utils.py
└── prompts/
    ├── extraction_prompt.md
    ├── analysis_prompt.md
    ├── report_prompt.md
    └── quality_check_prompt.md
```

## 使用说明

1. 在侧边栏配置 DeepSeek API Key、Base URL、模型、Temperature 和最大输出 Token。
2. 选择分析类型、报告深度和是否启用质量检查。
3. 在主页面选择 URL 分析或文本粘贴分析。
4. 查看抓取预览和生成报告。
5. 使用下载按钮导出 Markdown，或保存到历史报告。

## 注意

- URL 抓取可能受网页反爬、登录权限、动态渲染等因素影响。抓取失败时，请切换到手动粘贴模式。
- 公开资料分析结果依赖输入资料质量和模型输出，请在业务决策前人工复核关键事实。
