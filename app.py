from __future__ import annotations

import streamlit as st

from agent.workflow import BatteryResearchAgent, format_run_markdown


st.set_page_config(
    page_title="BatteryLab Agent",
    page_icon="battery",
    layout="wide",
)

st.title("BatteryLab Agent")
st.caption("面向电池方向的科研选题、技术路线、实验设计和研究复盘助手")

with st.sidebar:
    st.header("运行设置")
    st.write("当前模型由 `.env` 中的 `OPENROUTER_MODEL` 决定，默认使用 `openai/gpt-oss-20b:free`。")
    st.write("一次完整运行包含 1 次本地工具检索和 4 次模型调用：任务规划、专业分析、审稿反思、报告生成。")
    st.write("免费模型可能需要 1-3 分钟，请等待页面逐步显示结果。")

topic = st.text_input(
    "电池研究主题",
    value="硅碳负极在锂离子电池中的膨胀抑制与循环寿命优化",
)

goal = st.text_area(
    "研究目标",
    value="帮助我梳理该方向的关键科学问题、可行技术路线、实验验证方案，并形成一份可用于组会讨论的研究报告。",
    height=110,
)

material = st.text_area(
    "已有资料或想法，可选",
    value="",
    height=180,
    placeholder="可以粘贴论文摘要、实验现象、导师要求、材料体系、性能数据等。没有资料也可以先运行。",
)

run_button = st.button("生成研究报告", type="primary")

if run_button:
    try:
        progress = st.progress(0, text="准备启动 Agent...")
        live_log = st.container()
        completed_steps = []

        def show_step(step):
            completed_steps.append(step)
            progress.progress(
                min(len(completed_steps) * 20, 100),
                text=f"已完成：{step.name}",
            )
            with live_log.expander(step.name, expanded=True):
                st.write(f"模型：{step.model}")
                st.write(f"Token 用量：{step.usage or '未返回 usage'}")
                st.markdown(step.output)

        with st.spinner("Agent 正在调用免费模型，请耐心等待..."):
            agent = BatteryResearchAgent()
            run = agent.run(topic=topic, goal=goal, material=material, on_step=show_step)

        st.success("报告生成完成")

        left, right = st.columns([2, 1])

        with left:
            st.subheader("最终报告")
            st.markdown(run.final_report)

        with right:
            st.subheader("执行日志")
            for step in run.steps:
                with st.expander(step.name, expanded=False):
                    st.write(f"模型：{step.model}")
                    st.write(f"Token 用量：{step.usage or '未返回 usage'}")
                    st.markdown(step.output)

        markdown = format_run_markdown(run)
        st.download_button(
            "下载 Markdown 报告",
            data=markdown.encode("utf-8"),
            file_name="batterylab_agent_report.md",
            mime="text/markdown",
        )

    except Exception as exc:
        st.error(f"运行失败：{exc}")
        st.info("如果看到 401，请检查 API Key；如果看到 429，说明免费模型可能达到频率或额度限制。")
else:
    st.info("输入研究主题后点击生成。建议先用默认主题跑一次，确认流程。")
