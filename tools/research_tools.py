"""
Tools for the Research Agent.
Handles data collection: stock prices, company news, and financial summaries.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timedelta
from typing import Any

try:
    import yfinance as yf
except ImportError:
    yf = None  # type: ignore[assignment]


def fetch_stock_data(ticker: str, period: str = "1mo") -> dict[str, Any]:
    """Fetch historical stock price data for a given ticker symbol.

    Args:
        ticker: Stock ticker symbol (e.g. 'AAPL', 'GOOGL').
        period: Time period for data ('1d', '5d', '1mo', '3mo', '6mo', '1y').

    Returns:
        Dictionary containing stock price history and basic statistics.
    """
    if yf is None:
        return {"error": "yfinance library not installed", "ticker": ticker}

    try:
        stock = yf.Ticker(ticker)
        hist = stock.history(period=period)

        if hist.empty:
            return {"error": f"No data found for ticker '{ticker}'", "ticker": ticker}

        latest = hist.iloc[-1]
        first = hist.iloc[0]
        price_change = ((latest["Close"] - first["Close"]) / first["Close"]) * 100

        return {
            "ticker": ticker.upper(),
            "period": period,
            "current_price": round(float(latest["Close"]), 2),
            "open_price": round(float(latest["Open"]), 2),
            "high": round(float(hist["High"].max()), 2),
            "low": round(float(hist["Low"].min()), 2),
            "volume_avg": int(hist["Volume"].mean()),
            "price_change_pct": round(price_change, 2),
            "data_points": len(hist),
            "start_date": hist.index[0].strftime("%Y-%m-%d"),
            "end_date": hist.index[-1].strftime("%Y-%m-%d"),
        }
    except Exception as exc:
        return {"error": str(exc), "ticker": ticker}


def fetch_company_info(ticker: str) -> dict[str, Any]:
    """Fetch company profile and fundamental information for a ticker.

    Args:
        ticker: Stock ticker symbol (e.g. 'AAPL').

    Returns:
        Dictionary with company name, sector, industry, market cap, and key ratios.
    """
    if yf is None:
        return {"error": "yfinance library not installed", "ticker": ticker}

    try:
        stock = yf.Ticker(ticker)
        info = stock.info

        return {
            "ticker": ticker.upper(),
            "company_name": info.get("longName", "N/A"),
            "sector": info.get("sector", "N/A"),
            "industry": info.get("industry", "N/A"),
            "country": info.get("country", "N/A"),
            "employees": info.get("fullTimeEmployees", "N/A"),
            "market_cap": info.get("marketCap", "N/A"),
            "pe_ratio": info.get("trailingPE", "N/A"),
            "forward_pe": info.get("forwardPE", "N/A"),
            "dividend_yield": info.get("dividendYield", "N/A"),
            "52_week_high": info.get("fiftyTwoWeekHigh", "N/A"),
            "52_week_low": info.get("fiftyTwoWeekLow", "N/A"),
            "analyst_rating": info.get("recommendationKey", "N/A"),
            "business_summary": (info.get("longBusinessSummary", "") or "")[:500],
        }
    except Exception as exc:
        return {"error": str(exc), "ticker": ticker}


def fetch_recent_news(ticker: str, max_articles: int = 5) -> dict[str, Any]:
    """Fetch recent news headlines for a company ticker.

    Args:
        ticker: Stock ticker symbol.
        max_articles: Maximum number of news articles to return (default 5).

    Returns:
        Dictionary containing a list of recent news articles.
    """
    if yf is None:
        return {"error": "yfinance library not installed", "ticker": ticker}

    try:
        stock = yf.Ticker(ticker)
        news = stock.news or []

        articles = []
        for article in news[:max_articles]:
            content = article.get("content", {})
            title = content.get("title", article.get("title", "No title"))
            summary = content.get("summary", article.get("summary", ""))
            pub_date = content.get("pubDate", article.get("providerPublishTime", ""))
            articles.append(
                {
                    "title": title,
                    "summary": summary[:300] if summary else "",
                    "published": str(pub_date),
                }
            )

        return {"ticker": ticker.upper(), "articles": articles, "count": len(articles)}
    except Exception as exc:
        return {"error": str(exc), "ticker": ticker}
