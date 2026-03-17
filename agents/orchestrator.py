"""
Agent Orchestrator — coordinates all specialist agents in a sequential pipeline.

Workflow:
  Research → Analysis → Report → Review → Optimization
"""

from __future__ import annotations

import os

from google.adk.agents import LlmAgent, SequentialAgent

from agents.analysis_agent import analysis_agent
from agents.optimization_agent import optimization_agent
from agents.report_agent import report_agent
from agents.research_agent import research_agent
from agents.review_agent import review_agent

_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

# ---------------------------------------------------------------------------
# Sequential pipeline: each agent passes its output to the next via session state
# ---------------------------------------------------------------------------

stock_analysis_pipeline = SequentialAgent(
    name="stock_analysis_pipeline",
    description=(
        "End-to-end stock analysis pipeline that automatically coordinates "
        "Research → Analysis → Report → Review → Optimization agents."
    ),
    sub_agents=[
        research_agent,
        analysis_agent,
        report_agent,
        review_agent,
        optimization_agent,
    ],
)

# ---------------------------------------------------------------------------
# Top-level coordinator with natural language routing
# ---------------------------------------------------------------------------

orchestrator = LlmAgent(
    name="orchestrator",
    model=_MODEL,
    description=(
        "The top-level coordinator for the multi-agent stock analysis system. "
        "Accepts a user goal and delegates to the appropriate pipeline or agent."
    ),
    instruction=(
        "You are the Orchestrator of an autonomous multi-agent stock analysis system.\n"
        "You coordinate five specialist agents that work together like a company:\n"
        "  • Research Agent — fetches stock data, company info, and news\n"
        "  • Analysis Agent — computes technical indicators and insights\n"
        "  • Report Agent   — assembles a structured Markdown report\n"
        "  • Review Agent   — validates completeness and data quality\n"
        "  • Optimization Agent — improves the report with executive summary and thesis\n\n"
        "When the user provides a stock analysis goal (e.g., 'Analyse AAPL'), "
        "extract the ticker symbol and delegate to the stock_analysis_pipeline sub-agent.\n\n"
        "If the user asks a general question about the system, answer it directly.\n"
        "Always be transparent about which agent is currently working and why."
    ),
    sub_agents=[stock_analysis_pipeline],
)
