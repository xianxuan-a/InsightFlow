# 任务

请基于信息抽取结果和原文，完成结构化分析。

分析类型：$analysis_type
报告深度：$report_depth

# 信息抽取结果

$extraction_json

# 原文资料

$source_text

# 输出要求

只输出 JSON，不要输出 Markdown、解释或代码块。

JSON 字段必须包含：

- `executive_summary`: 3 到 6 条核心结论。
- `structured_insights`: 按主题组织的洞察列表，每条包含 `insight`、`evidence`、`confidence`。
- `strengths`: 资料对象的优势或正向信号。
- `weaknesses`: 资料对象的短板或疑点。
- `market_or_context`: 市场、行业、用户或竞争背景。
- `differentiation`: 差异化定位或可比较特征。
- `actionable_recommendations`: 可执行建议，每条包含 `action`、`reason`、`priority`。
- `follow_up_questions`: 后续需要验证的问题。
- `assumptions`: 分析中使用的推断和假设。

要求：

- 必须区分事实和推断。
- 不要使用资料中没有依据的具体数字。
- 对不确定内容使用低置信度或放入 `follow_up_questions`。
- 如果是竞品分析，请突出竞争对比和可借鉴点。
- 如果是产品分析，请突出目标用户、价值主张、功能和改进建议。
- 如果是公司资料分析，请突出业务模式、能力、风险和增长线索。
- 如果是行业资料分析，请突出趋势、驱动因素、约束和机会。
