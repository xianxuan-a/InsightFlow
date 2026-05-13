# 任务

请检查以下分析报告质量。

分析类型：$analysis_type
报告深度：$report_depth

# 信息抽取 JSON

$extraction_json

# Markdown 报告

$report_markdown

# 输出要求

只输出 JSON，不要输出 Markdown、解释或代码块。

JSON 字段必须包含：

- `score`: 0 到 100 的整数。
- `passed`: 布尔值，80 分及以上为 true。
- `issues`: 发现的问题列表。
- `missing_sections`: 缺失或薄弱的报告部分。
- `hallucination_risks`: 可能缺少证据支撑的说法。
- `suggestions`: 改进建议列表。
- `final_note`: 一句话总结。

检查维度：

- 是否覆盖资料概览、关键信息、分析、风险、建议和后续问题。
- 是否基于输入资料，没有明显编造。
- 是否区分事实和推断。
- 是否具有可执行建议。
- 是否符合所选报告深度。
