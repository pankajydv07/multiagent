"""
Review Agent — validates the generated report for completeness and data quality.
"""

from __future__ import annotations

import os

from google.adk.agents import LlmAgent

from tools.review_tools import check_data_quality, validate_report

_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

review_agent = LlmAgent(
    name="review_agent",
    model=_MODEL,
    description=(
        "Validates the completeness and data quality of the generated stock report, "
        "flagging any missing sections or data quality issues."
    ),
    instruction=(
        "You are the Review Agent in a stock analysis pipeline.\n"
        "You receive the Markdown report and the raw data used to create it.\n\n"
        "Steps:\n"
        "1. Call validate_report(report) to check that all required sections are present.\n"
        "2. Call check_data_quality(stock_data, company_info) to assess data completeness.\n"
        "3. Produce a review summary that includes:\n"
        "   - Validation status (passed / failed) and any missing sections.\n"
        "   - Data quality score and any warnings.\n"
        "   - Specific recommendations for the Optimization Agent to address.\n"
        "4. If critical issues are found (quality_score < 50 or missing required sections), "
        "clearly state that the report needs revision.\n"
        "5. Otherwise, mark the report as APPROVED.\n\n"
        "Be specific and actionable in your feedback."
    ),
    tools=[validate_report, check_data_quality],
)
