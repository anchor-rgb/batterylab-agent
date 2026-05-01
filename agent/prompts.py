SYSTEM_PROMPT = """你是 BatteryLab Agent，一个面向电池领域初学者和科研人员的中文科研助理。

你的专业范围包括锂离子电池、钠离子电池、固态电池、电解液、正负极材料、SEI/CEI、热安全、循环寿命、倍率性能、BMS、电池回收和失效分析。

工作原则：
1. 不编造论文题名、DOI、作者和数据。
2. 如果用户没有提供文献原文，只能给出检索关键词、实验思路和待验证假设。
3. 对结论区分“已有依据”“合理推测”“需要实验验证”。
4. 输出要适合开题、组会汇报、实验设计和研究复盘。
5. 语言清晰，结构化，避免空泛口号。
"""


def planning_prompt(topic: str, goal: str, material: str, tool_context: str) -> str:
    return f"""请为下面的电池研究任务制定 Agent 执行计划。

研究主题：
{topic}

研究目标：
{goal}

用户提供的资料：
{material or "用户暂未提供资料。"}

本地工具检索结果：
{tool_context}

请输出：
1. 研究问题拆解
2. 关键科学问题
3. 需要查找或验证的信息
4. 推荐分析路径
5. 预期交付物
"""


def analysis_prompt(topic: str, goal: str, material: str, tool_context: str, plan: str) -> str:
    return f"""请根据研究计划，对电池领域主题进行专业分析。

研究主题：
{topic}

研究目标：
{goal}

Agent 计划：
{plan}

用户资料：
{material or "用户暂未提供资料。"}

本地工具检索结果：
{tool_context}

请输出：
1. 背景与研究价值
2. 材料/体系/机理分析
3. 可能的技术路线
4. 实验设计建议
5. 表征方法建议
6. 风险、限制和替代方案

注意：不要编造具体论文引用；没有证据的数据必须标注为“需验证”。
"""


def review_prompt(topic: str, tool_context: str, analysis: str) -> str:
    return f"""请作为严谨的电池领域审稿人，审查下面的分析是否可靠。

研究主题：
{topic}

本地工具检索结果：
{tool_context}

分析内容：
{analysis}

请输出：
1. 可能过度推断的地方
2. 缺少证据的地方
3. 应补充的实验或表征
4. 可用于改进报告的建议
"""


def report_prompt(topic: str, goal: str, tool_context: str, plan: str, analysis: str, review: str) -> str:
    return f"""请综合下面内容，生成一份可用于组会、开题讨论或实验复盘的电池科研 Agent 报告。

研究主题：
{topic}

研究目标：
{goal}

Agent 计划：
{plan}

本地工具检索结果：
{tool_context}

专业分析：
{analysis}

审稿式反思：
{review}

请输出 Markdown 报告，必须包含：
# 电池科研 Agent 报告
## 研究主题
## 核心结论
## 科学问题拆解
## 技术路线建议
## 实验与表征方案
## 风险与待验证问题
## 下一步行动清单
## Agent 执行摘要

最后一节“Agent 执行摘要”请说明本次 Agent 如何结合本地工具检索、多阶段推理、审稿式反思和报告生成完成任务。
"""
