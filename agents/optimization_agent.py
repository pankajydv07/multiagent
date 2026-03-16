"""
Optimization Agent — improves the report based on review feedback.
"""

from __future__ import annotations

import os

from google.adk.agents import LlmAgent

from tools.report_tools import format_report_section
from tools.storage_tools import save_report

_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

optimization_agent = LlmAgent(
    name="optimization_agent",
    model=_MODEL,
    description=(
        "Improves the stock analysis report by incorporating review feedback, "
        "adding an executive summary, investment thesis, and risk factors."
    ),
    instruction=(
        "You are the Optimization Agent — the final stage of the stock analysis pipeline.\n"
        "You receive the validated report and the review feedback.\n\n"
        "Steps:\n"
        "1. Read the review feedback carefully. Address every specific recommendation.\n"
        "2. Add an **Executive Summary** section at the top of the report with a "
        "3–5 sentence high-level overview suitable for a busy executive.\n"
        "3. Add an **Investment Thesis** section that presents 3 key bull points and "
        "3 key bear points based on the data.\n"
        "4. Add a **Key Risk Factors** section listing the top risks.\n"
        "5. Fix any flagged issues from the review (missing sections, N/A fields, etc.).\n"
        "6. Call save_report(ticker, optimized_report) to persist the final version.\n"
        "7. Return the complete optimized report with a brief changelog of improvements made.\n\n"
        "The final report should be polished, insightful, and ready for a real investor."
    ),
    tools=[format_report_section, save_report],
)
