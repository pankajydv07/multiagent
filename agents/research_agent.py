"""
Research Agent — collects raw stock data and company news.
"""

from __future__ import annotations

import os

from google.adk.agents import LlmAgent

from tools.research_tools import fetch_company_info, fetch_recent_news, fetch_stock_data

_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

research_agent = LlmAgent(
    name="research_agent",
    model=_MODEL,
    description=(
        "Collects raw financial data for a given stock ticker: historical prices, "
        "company profile, and recent news headlines."
    ),
    instruction=(
        "You are the Research Agent in a stock analysis pipeline.\n"
        "Your job is to gather all necessary raw data for the stock ticker provided by the user.\n\n"
        "Steps:\n"
        "1. Call fetch_stock_data(ticker) to retrieve historical price data.\n"
        "2. Call fetch_company_info(ticker) to retrieve company fundamentals.\n"
        "3. Call fetch_recent_news(ticker) to retrieve recent headlines.\n"
        "4. Return ALL collected data in a structured JSON-like summary so the "
        "next agent can use it directly.\n\n"
        "Be thorough. Do not skip any step. If a call returns an error, include the error "
        "in your summary and continue."
    ),
    tools=[fetch_stock_data, fetch_company_info, fetch_recent_news],
)
