# 任务

请从以下公开资料中抽取结构化信息。

分析类型：$analysis_type
报告深度：$report_depth

# 来源元信息

$source_meta

# 原始资料

$source_text

# 输出要求

只输出 JSON，不要输出 Markdown、解释或代码块。

JSON 字段必须包含：

- `source_overview`: 资料主题、对象、来源线索。
- `key_entities`: 涉及的公司、产品、品牌、人物、行业、地区等。
- `core_facts`: 原文明确给出的关键事实。
- `claims_and_messages`: 资料表达的主要主张、定位或价值点。
- `data_points`: 明确的数据、指标、时间、规模、价格、融资、用户量等。
- `target_audience`: 目标用户、客户或受众。
- `products_or_services`: 产品、服务、功能、方案或业务线。
- `pain_points`: 用户痛点、市场问题、业务挑战。
- `opportunities`: 资料中体现的机会或增长点。
- `risks_or_uncertainties`: 风险、不确定性、缺失信息。
- `evidence_quotes`: 能支撑判断的短句证据，最多 8 条。
- `unknowns`: 资料不足以判断的问题。

如果某个字段无法从资料中得到，请使用空数组或空字符串，不要编造。
