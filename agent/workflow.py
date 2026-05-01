from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable

from .prompts import SYSTEM_PROMPT, analysis_prompt, planning_prompt, report_prompt, review_prompt
from .provider import OpenRouterProvider
from .tools import build_tool_context


@dataclass
class AgentStep:
    name: str
    output: str
    model: str
    usage: dict[str, Any] = field(default_factory=dict)


@dataclass
class AgentRun:
    topic: str
    goal: str
    created_at: str
    steps: list[AgentStep]
    final_report: str


class BatteryResearchAgent:
    def __init__(self) -> None:
        self.llm = OpenRouterProvider()

    def _ask(self, user_prompt: str, max_tokens: int = 1400) -> AgentStep:
        result = self.llm.chat(
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            max_tokens=max_tokens,
        )
        return AgentStep(name="", output=result.content, model=result.model, usage=result.usage)

    def run(
        self,
        topic: str,
        goal: str,
        material: str,
        on_step: Callable[[AgentStep], None] | None = None,
    ) -> AgentRun:
        topic = topic.strip()
        goal = goal.strip()
        material = material.strip()

        if not topic:
            raise ValueError("请先输入电池研究主题。")
        if not goal:
            goal = "形成一个可执行的科研问题拆解、技术路线和实验验证方案。"

        steps: list[AgentStep] = []

        tool_context = build_tool_context(topic, goal, material)
        tool_step = AgentStep(
            name="0. 本地工具检索",
            output=tool_context.to_markdown(),
            model="local-tools",
            usage={"llm_calls": 0},
        )
        steps.append(tool_step)
        if on_step:
            on_step(tool_step)

        plan = self._ask(planning_prompt(topic, goal, material, tool_step.output), max_tokens=1200)
        plan.name = "1. 任务规划"
        steps.append(plan)
        if on_step:
            on_step(plan)

        analysis = self._ask(analysis_prompt(topic, goal, material, tool_step.output, plan.output), max_tokens=1800)
        analysis.name = "2. 专业分析"
        steps.append(analysis)
        if on_step:
            on_step(analysis)

        review = self._ask(review_prompt(topic, tool_step.output, analysis.output), max_tokens=1200)
        review.name = "3. 审稿反思"
        steps.append(review)
        if on_step:
            on_step(review)

        report = self._ask(report_prompt(topic, goal, tool_step.output, plan.output, analysis.output, review.output), max_tokens=2200)
        report.name = "4. 报告生成"
        steps.append(report)
        if on_step:
            on_step(report)

        return AgentRun(
            topic=topic,
            goal=goal,
            created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            steps=steps,
            final_report=report.output,
        )


def format_run_markdown(run: AgentRun) -> str:
    lines = [
        f"# Battery Research Agent Run",
        "",
        f"- 主题：{run.topic}",
        f"- 目标：{run.goal}",
        f"- 时间：{run.created_at}",
        "",
        run.final_report,
        "",
        "## Agent 执行日志",
    ]

    for step in run.steps:
        lines.extend(
            [
                "",
                f"### {step.name}",
                f"- 模型：{step.model}",
                f"- Token 用量：{step.usage or 'OpenRouter 未返回 usage'}",
                "",
                step.output,
            ]
        )

    return "\n".join(lines)
