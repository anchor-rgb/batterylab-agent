# BatteryLab Agent

BatteryLab Agent is a lightweight research assistant for battery science. It helps users turn an early research idea into a structured research plan, mechanism analysis, experiment checklist, reviewer-style critique, and Markdown report.

The project is intentionally small enough to run locally, but it is not just a chat prompt wrapper. It combines a local rule-based tool layer with LLM reasoning:

```text
User topic
  -> local domain classifier
  -> local battery knowledge cards
  -> experiment checklist builder
  -> LLM planner
  -> LLM analyst
  -> LLM reviewer
  -> LLM report writer
```

## Features

- Detects battery research subdomains such as silicon anodes, cycle-life prediction, solid-state batteries, and thermal safety.
- Builds local tool context before calling the language model.
- Produces a multi-stage agent trace instead of a single opaque answer.
- Generates research questions, technical routes, experiment plans, characterization suggestions, risks, and next actions.
- Runs as a local Streamlit app with an OpenRouter-compatible model provider.

## Quick Start

```powershell
cd battery_research_agent
pip install -r requirements.txt
streamlit run app.py
```

Then open:

```text
http://localhost:8501
```

