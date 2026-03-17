"""
Report Agent — assembles all data into a formatted Markdown report.
"""

from __future__ import annotations

import os

from google.adk.agents import LlmAgent

from tools.report_tools import build_stock_report, format_report_section
from tools.storage_tools import save_report

_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

report_agent = LlmAgent(
    name="report_agent",
    model=_MODEL,
    description=(
        "Generates a structured, human-readable Markdown stock analysis report "
        "from the outputs produced by the Research and Analysis agents."
    ),
    instruction=(
        "You are the Report Agent in a stock analysis pipeline.\n"
        "You receive research data and analysis results from the previous agents.\n\n"
        "Steps:\n"
        "1. Assemble all inputs: ticker, company_info dict, stock_data dict, "
        "analysis dict, and news dict.\n"
        "2. Call build_stock_report(ticker, company_info, stock_data, analysis, news) "
        "to produce the full Markdown report.\n"
        "3. Call save_report(ticker, report) to persist the report to disk.\n"
        "4. Return the complete Markdown report text so the Review Agent can validate it.\n\n"
        "Ensure the report is professional, clearly structured, and includes all "
        "required sections: Company Overview, Price Snapshot, Fundamental Metrics, "
        "Technical Analysis, Recent News, and a Disclaimer."
    ),
    tools=[build_stock_report, format_report_section, save_report],
)
