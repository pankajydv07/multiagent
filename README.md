# multiagent

A production-ready **Multi-Agent Stock Analysis System** built with [Google ADK (Agent Development Kit)](https://github.com/google/adk-python).

Five AI agents collaborate autonomously — like employees inside a company — to take a stock ticker and produce a polished investment analysis report without any human intervention.

---

## Architecture

```
User Goal (e.g. "Analyse AAPL")
        │
        ▼
┌─────────────────────┐
│     Orchestrator     │  (LlmAgent — top-level coordinator)
└────────┬────────────┘
         │  delegates to
         ▼
┌─────────────────────────────────────────────────────────┐
│            Stock Analysis Pipeline (SequentialAgent)    │
│                                                         │
│  1. Research Agent   → fetch prices, info, news         │
│  2. Analysis Agent   → moving averages, RSI, volatility │
│  3. Report Agent     → build Markdown report            │
│  4. Review Agent     → validate completeness & quality  │
│  5. Optimization Agent → add exec summary & thesis      │
└─────────────────────────────────────────────────────────┘
         │
         ▼
  outputs/<TICKER>_report_<timestamp>.md
```

Supporting infrastructure:

| Component  | Role |
|------------|------|
| **PostgreSQL** | Persistent storage for agent memory, tasks, decisions |
| **Redis**      | Agent-to-agent messaging, task queues, coordination |
| **Docker**     | Each agent service is containerised for isolation |

---

## Agents

| Agent | Responsibility | Tools |
|-------|----------------|-------|
| **Research Agent** | Collects stock prices, company info, and recent news | `fetch_stock_data`, `fetch_company_info`, `fetch_recent_news` |
| **Analysis Agent** | Computes SMAs, RSI, volatility, and an insight summary | `calculate_moving_averages`, `calculate_rsi`, `calculate_volatility`, `generate_technical_summary` |
| **Report Agent** | Assembles a structured Markdown report | `build_stock_report`, `save_report` |
| **Review Agent** | Validates completeness and data quality | `validate_report`, `check_data_quality` |
| **Optimization Agent** | Adds executive summary, investment thesis, risk factors | `format_report_section`, `save_report` |

---

## Quick Start

### 1. Prerequisites

- Python 3.11+
- A **Google AI API key** — get one at [aistudio.google.com](https://aistudio.google.com)

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment

```bash
cp .env.example .env
# Edit .env and set GOOGLE_API_KEY=your_key_here
```

### 4. Run

**Interactive mode:**

```bash
python main.py
```

```
You: Analyse AAPL
[Orchestrator is working…]
Orchestrator: # Stock Analysis Report: Apple Inc. (AAPL) ...
```

**Single ticker (non-interactive):**

```bash
python main.py --ticker AAPL --period 3mo
```

Generated reports are saved to `outputs/`.

---

## Docker (full stack)

```bash
cp .env.example .env   # set GOOGLE_API_KEY
docker compose up --build
```

This starts:
- **app** — the multi-agent orchestrator
- **postgres** — PostgreSQL 16 on port 5432
- **redis** — Redis 7 on port 6379

---

## Running Tests

```bash
pytest tests/ -v
```

All tests are fast, offline unit tests that do **not** require an API key.

---

## Project Layout

```
multiagent/
├── agents/
│   ├── __init__.py
│   ├── analysis_agent.py       # Technical indicator agent
│   ├── optimization_agent.py   # Report enhancement agent
│   ├── orchestrator.py         # Coordinator + SequentialAgent pipeline
│   ├── report_agent.py         # Markdown report builder
│   ├── research_agent.py       # Data collection agent
│   └── review_agent.py         # Validation agent
├── tools/
│   ├── __init__.py
│   ├── analysis_tools.py       # SMA, RSI, volatility calculations
│   ├── report_tools.py         # Markdown report assembly
│   ├── research_tools.py       # yfinance data fetchers
│   ├── review_tools.py         # Report validators
│   └── storage_tools.py        # File persistence helpers
├── tests/
│   └── test_tools.py           # 33 unit tests for all tool modules
├── outputs/                    # Generated reports (git-ignored)
├── .env.example
├── docker-compose.yml
├── Dockerfile
├── main.py                     # CLI entry point
├── README.md
└── requirements.txt
```

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| AI framework | [Google ADK](https://github.com/google/adk-python) |
| LLM | Gemini 2.0 Flash (configurable via `GEMINI_MODEL`) |
| Stock data | [yfinance](https://github.com/ranaroussi/yfinance) |
| Persistence | PostgreSQL 16 + SQLAlchemy |
| Messaging | Redis 7 |
| Containers | Docker + Docker Compose |
| API | FastAPI + Strawberry GraphQL |

---

## Research Contribution

This system demonstrates:

- **Multi-Agent Collaboration** — five specialised agents with defined roles
- **Task Decomposition** — a complex goal is broken into sequential subtasks
- **Autonomous Planning** — the orchestrator delegates without human intervention
- **Sequential Workflow** — ADK's `SequentialAgent` wires agents into a reliable pipeline

Possible paper title: *"Design of Autonomous Multi-Agent AI Systems for Collaborative Task Execution using Google ADK"*

---

## License

Apache 2.0