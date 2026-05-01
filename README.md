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

## Configuration

Create a local `.env` file:

```env
LLM_PROVIDER=openrouter
OPENROUTER_API_KEY=your_openrouter_api_key_here
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
OPENROUTER_MODEL=openai/gpt-oss-20b:free
```

Do not commit `.env`. Use `.env.example` as the public template.

## Project Structure

```text
agent/
  provider.py   # OpenRouter-compatible model client
  prompts.py    # Planner, analyst, reviewer, writer prompts
  tools.py      # Local battery-domain tools and knowledge cards
  workflow.py   # Agent orchestration and trace formatting
app.py          # Streamlit UI
data/           # Example materials
```

## What Makes It an Agent?

This project is an agent prototype because it does more than send one prompt to a model:

- It decomposes the task into staged roles.
- It calls local tools before model reasoning.
- It passes intermediate artifacts forward.
- It keeps an execution trace.
- It includes a reviewer stage that critiques the analysis before the final report.

It is still a compact educational agent, not a full autonomous lab system. Natural next steps include literature search, PDF ingestion, citation management, experiment data parsing, and persistent memory.
