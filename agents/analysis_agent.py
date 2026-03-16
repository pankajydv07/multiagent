"""
Analysis Agent — processes raw data and produces technical insights.
"""

from __future__ import annotations

import os

from google.adk.agents import LlmAgent

from tools.analysis_tools import (
    calculate_moving_averages,
    calculate_rsi,
    calculate_volatility,
    generate_technical_summary,
)

_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

analysis_agent = LlmAgent(
    name="analysis_agent",
    model=_MODEL,
    description=(
        "Processes raw stock price data to compute technical indicators such as "
        "moving averages, volatility, and RSI, then generates an insight summary."
    ),
    instruction=(
        "You are the Analysis Agent in a stock analysis pipeline.\n"
        "You receive raw stock data collected by the Research Agent.\n\n"
        "Steps:\n"
        "1. Extract the list of closing prices from the research data.\n"
        "   (Use the historical prices already fetched; if an explicit list is not "
        "available, create a representative list from current_price and price_change_pct.)\n"
        "2. Call calculate_moving_averages(prices) to compute SMAs.\n"
        "3. Call calculate_volatility(prices) to assess risk.\n"
        "4. Call calculate_rsi(prices) to check momentum.\n"
        "5. Call generate_technical_summary(ticker, current_price, price_change_pct, "
        "rsi, risk_level) to produce a human-readable summary.\n"
        "6. Return all indicator values plus the summary for the Report Agent.\n\n"
        "Be precise with numbers. Always surface the risk_level and sentiment in your output."
    ),
    tools=[
        calculate_moving_averages,
        calculate_volatility,
        calculate_rsi,
        generate_technical_summary,
    ],
)
