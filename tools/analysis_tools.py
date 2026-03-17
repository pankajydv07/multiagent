"""
Tools for the Analysis Agent.
Performs financial calculations and generates insights from raw data.
"""

from __future__ import annotations

import math
from typing import Any


def calculate_moving_averages(prices: list[float], windows: list[int] | None = None) -> dict[str, Any]:
    """Calculate simple moving averages (SMA) for a list of closing prices.

    Args:
        prices: Ordered list of closing prices (oldest to newest).
        windows: List of window sizes to compute (default [7, 14, 30]).

    Returns:
        Dictionary mapping each window size to its computed SMA value.
    """
    if windows is None:
        windows = [7, 14, 30]

    if not prices:
        return {"error": "No price data provided"}

    results: dict[str, Any] = {"price_count": len(prices), "averages": {}}
    for w in windows:
        if len(prices) >= w:
            sma = sum(prices[-w:]) / w
            results["averages"][f"sma_{w}"] = round(sma, 2)
        else:
            results["averages"][f"sma_{w}"] = None
    return results


def calculate_volatility(prices: list[float]) -> dict[str, Any]:
    """Calculate price volatility (standard deviation of daily returns).

    Args:
        prices: Ordered list of closing prices (oldest to newest).

    Returns:
        Dictionary with daily_volatility, annualized_volatility, and risk_level.
    """
    if len(prices) < 2:
        return {"error": "At least 2 price points required for volatility calculation"}

    daily_returns = [
        (prices[i] - prices[i - 1]) / prices[i - 1]
        for i in range(1, len(prices))
    ]
    mean_return = sum(daily_returns) / len(daily_returns)
    variance = sum((r - mean_return) ** 2 for r in daily_returns) / len(daily_returns)
    daily_vol = math.sqrt(variance)
    annual_vol = daily_vol * math.sqrt(252)

    if annual_vol < 0.15:
        risk_level = "Low"
    elif annual_vol < 0.30:
        risk_level = "Medium"
    else:
        risk_level = "High"

    return {
        "daily_volatility": round(daily_vol, 4),
        "annualized_volatility": round(annual_vol, 4),
        "annualized_volatility_pct": round(annual_vol * 100, 2),
        "risk_level": risk_level,
    }


def calculate_rsi(prices: list[float], period: int = 14) -> dict[str, Any]:
    """Calculate the Relative Strength Index (RSI) for a list of prices.

    Args:
        prices: Ordered list of closing prices (oldest to newest).
        period: RSI period (default 14).

    Returns:
        Dictionary with rsi_value and a signal indicating overbought/oversold/neutral.
    """
    if len(prices) < period + 1:
        return {"error": f"Need at least {period + 1} prices to compute RSI"}

    deltas = [prices[i] - prices[i - 1] for i in range(1, len(prices))]
    recent = deltas[-period:]
    gains = [d for d in recent if d > 0]
    losses = [-d for d in recent if d < 0]

    avg_gain = sum(gains) / period if gains else 0.0
    avg_loss = sum(losses) / period if losses else 0.0

    if avg_loss == 0:
        rsi = 100.0
    else:
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))

    if rsi >= 70:
        signal = "Overbought"
    elif rsi <= 30:
        signal = "Oversold"
    else:
        signal = "Neutral"

    return {"rsi": round(rsi, 2), "signal": signal, "period": period}


def generate_technical_summary(
    ticker: str,
    current_price: float,
    price_change_pct: float,
    rsi: float,
    risk_level: str,
) -> dict[str, Any]:
    """Combine technical indicators into a plain-language summary.

    Args:
        ticker: Stock ticker symbol.
        current_price: Latest closing price.
        price_change_pct: Percentage price change over the analysis period.
        rsi: Current RSI value.
        risk_level: Risk classification ('Low', 'Medium', 'High').

    Returns:
        Dictionary with a human-readable summary and overall sentiment.
    """
    trend = "upward" if price_change_pct > 0 else "downward"
    strength = "strong" if abs(price_change_pct) > 5 else "moderate" if abs(price_change_pct) > 2 else "mild"

    if rsi >= 70:
        momentum = "overbought — potential pullback expected"
        sentiment = "Bearish"
    elif rsi <= 30:
        momentum = "oversold — potential bounce expected"
        sentiment = "Bullish"
    else:
        momentum = "neutral momentum"
        sentiment = "Neutral"

    summary = (
        f"{ticker} shows a {strength} {trend} trend ({price_change_pct:+.2f}%) "
        f"with {momentum} (RSI {rsi:.1f}). "
        f"Risk level is assessed as {risk_level}."
    )

    return {
        "ticker": ticker,
        "current_price": current_price,
        "summary": summary,
        "sentiment": sentiment,
        "trend": trend,
        "risk_level": risk_level,
    }
