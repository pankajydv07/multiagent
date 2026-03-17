"""Tests for the tool functions used by the multi-agent system.

These tests are intentionally fast and do NOT require a live API key or network
access — they validate the pure-Python logic inside each tool module.
"""

from __future__ import annotations

import math
import sys
import os

# Ensure the project root is on sys.path so tools can be imported directly.
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest

from tools.analysis_tools import (
    calculate_moving_averages,
    calculate_rsi,
    calculate_volatility,
    generate_technical_summary,
)
from tools.report_tools import _format_market_cap, build_stock_report, format_report_section
from tools.review_tools import check_data_quality, validate_report
from tools.storage_tools import load_report, save_report


# ---------------------------------------------------------------------------
# analysis_tools
# ---------------------------------------------------------------------------


class TestCalculateMovingAverages:
    def test_basic(self):
        prices = list(range(1, 32))  # 31 prices
        result = calculate_moving_averages(prices, windows=[7, 14, 30])
        assert result["averages"]["sma_7"] == pytest.approx(sum(prices[-7:]) / 7)
        assert result["averages"]["sma_14"] == pytest.approx(sum(prices[-14:]) / 14)
        assert result["averages"]["sma_30"] == pytest.approx(sum(prices[-30:]) / 30)

    def test_window_larger_than_data_returns_none(self):
        prices = [10.0, 11.0, 12.0]
        result = calculate_moving_averages(prices, windows=[7])
        assert result["averages"]["sma_7"] is None

    def test_empty_prices_returns_error(self):
        result = calculate_moving_averages([], windows=[7])
        assert "error" in result

    def test_default_windows(self):
        prices = list(range(1, 35))
        result = calculate_moving_averages(prices)
        assert "sma_7" in result["averages"]
        assert "sma_14" in result["averages"]
        assert "sma_30" in result["averages"]


class TestCalculateVolatility:
    def test_returns_expected_keys(self):
        prices = [100, 102, 101, 105, 103, 107, 106]
        result = calculate_volatility(prices)
        assert "daily_volatility" in result
        assert "annualized_volatility" in result
        assert "risk_level" in result

    def test_risk_level_low(self):
        # Constant prices → zero volatility → Low risk
        prices = [100.0] * 20
        result = calculate_volatility(prices)
        assert result["daily_volatility"] == 0.0
        assert result["risk_level"] == "Low"

    def test_insufficient_data_returns_error(self):
        result = calculate_volatility([100.0])
        assert "error" in result

    def test_annualised_approx(self):
        prices = [100, 102, 101, 105, 103, 107]
        result = calculate_volatility(prices)
        # Values are rounded to 4 dp so compare with a loose absolute tolerance.
        assert result["annualized_volatility"] == pytest.approx(
            result["daily_volatility"] * math.sqrt(252), abs=1e-3
        )


class TestCalculateRsi:
    def test_neutral_rsi(self):
        # Alternating small up/down → RSI near 50
        prices = [100 + (i % 2) * 1 for i in range(20)]
        result = calculate_rsi(prices)
        assert 0 <= result["rsi"] <= 100
        assert result["signal"] in {"Overbought", "Oversold", "Neutral"}

    def test_overbought(self):
        # Monotonically rising prices → RSI 100
        prices = [float(i) for i in range(1, 30)]
        result = calculate_rsi(prices)
        assert result["rsi"] >= 70
        assert result["signal"] == "Overbought"

    def test_all_gains_no_losses_rsi_is_100(self):
        # When there are only gains and no losses, avg_loss == 0 → RSI must be exactly 100.
        prices = [float(i) for i in range(100, 120)]  # strictly monotonically increasing
        result = calculate_rsi(prices)
        assert result["rsi"] == 100.0
        assert result["signal"] == "Overbought"

    def test_oversold(self):
        # Monotonically falling prices → RSI near 0
        prices = [float(30 - i) for i in range(29)]
        result = calculate_rsi(prices)
        assert result["rsi"] <= 30
        assert result["signal"] == "Oversold"

    def test_insufficient_data_returns_error(self):
        result = calculate_rsi([100.0, 101.0], period=14)
        assert "error" in result


class TestGenerateTechnicalSummary:
    def test_basic_output(self):
        result = generate_technical_summary("AAPL", 175.0, 3.5, 55.0, "Low")
        assert result["ticker"] == "AAPL"
        assert "upward" in result["summary"]
        assert result["sentiment"] == "Neutral"

    def test_bearish_overbought(self):
        result = generate_technical_summary("AAPL", 200.0, 10.0, 75.0, "Medium")
        assert result["sentiment"] == "Bearish"

    def test_bullish_oversold(self):
        result = generate_technical_summary("TSLA", 150.0, -8.0, 25.0, "High")
        assert result["sentiment"] == "Bullish"


# ---------------------------------------------------------------------------
# report_tools
# ---------------------------------------------------------------------------


class TestFormatReportSection:
    def test_default_level(self):
        output = format_report_section("Title", "Content")
        assert output.startswith("## Title")
        assert "Content" in output

    def test_custom_level(self):
        output = format_report_section("H1", "body", level=1)
        assert output.startswith("# H1")

    def test_level_clamped(self):
        output = format_report_section("Big", "text", level=0)
        assert output.startswith("# ")


class TestBuildStockReport:
    _company_info = {
        "company_name": "Apple Inc.",
        "sector": "Technology",
        "industry": "Consumer Electronics",
        "country": "US",
        "employees": 150000,
        "market_cap": 3_000_000_000_000,
        "pe_ratio": 28.5,
        "forward_pe": 25.0,
        "dividend_yield": 0.005,
        "52_week_high": 200.0,
        "52_week_low": 140.0,
        "analyst_rating": "buy",
        "business_summary": "Apple designs iPhones.",
    }
    _stock_data = {
        "current_price": 175.0,
        "open_price": 174.0,
        "high": 180.0,
        "low": 165.0,
        "volume_avg": 60_000_000,
        "price_change_pct": 5.2,
    }
    _analysis = {
        "sentiment": "Neutral",
        "trend": "upward",
        "risk_level": "Low",
        "summary": "Apple shows a mild upward trend.",
    }
    _news = {
        "articles": [
            {"title": "Apple hits ATH", "published": "2025-01-01", "summary": ""},
        ]
    }

    def test_contains_required_sections(self):
        result = build_stock_report("AAPL", self._company_info, self._stock_data, self._analysis, self._news)
        report = result["report"]
        for section in [
            "Company Overview",
            "Price Snapshot",
            "Fundamental Metrics",
            "Technical Analysis",
            "Recent News",
            "Disclaimer",
        ]:
            assert section in report, f"Missing section: {section}"

    def test_ticker_in_report(self):
        result = build_stock_report("AAPL", self._company_info, self._stock_data, self._analysis, self._news)
        assert "AAPL" in result["report"]


class TestFormatMarketCap:
    def test_trillions(self):
        assert "T" in _format_market_cap(3_000_000_000_000)

    def test_billions(self):
        assert "B" in _format_market_cap(500_000_000_000)

    def test_millions(self):
        assert "M" in _format_market_cap(500_000_000)

    def test_na(self):
        assert _format_market_cap(None) == "N/A"
        assert _format_market_cap("N/A") == "N/A"


# ---------------------------------------------------------------------------
# review_tools
# ---------------------------------------------------------------------------


class TestValidateReport:
    _valid_report = (
        "## Company Overview\n\n...\n"
        "## Price Snapshot\n\n...\n"
        "## Fundamental Metrics\n\n...\n"
        "## Technical Analysis\n\n...\n"
        "## Recent News\n\n...\n"
        "## Disclaimer\n\n..."
    )

    def test_valid_report(self):
        result = validate_report(self._valid_report)
        assert result["is_valid"] is True
        assert result["missing_sections"] == []

    def test_missing_section(self):
        partial = self._valid_report.replace("## Disclaimer\n\n...", "")
        result = validate_report(partial)
        assert result["is_valid"] is False
        assert "Disclaimer" in result["missing_sections"]

    def test_empty_report(self):
        result = validate_report("")
        assert result["is_valid"] is False


class TestCheckDataQuality:
    def test_good_data(self):
        stock = {"current_price": 175.0, "data_points": 22, "price_change_pct": 5.0}
        info = {"company_name": "Apple", "sector": "Tech", "pe_ratio": 28.0}
        result = check_data_quality(stock, info)
        assert result["quality_score"] == 100
        assert result["status"] == "Good"

    def test_error_in_stock_data(self):
        stock = {"error": "No data"}
        info = {"company_name": "Apple", "sector": "Tech", "pe_ratio": 28.0}
        result = check_data_quality(stock, info)
        assert result["quality_score"] < 100
        assert any("Stock data error" in w for w in result["warnings"])

    def test_missing_company_fields(self):
        stock = {"current_price": 175.0, "data_points": 22, "price_change_pct": 5.0}
        info = {"company_name": "N/A", "sector": None, "pe_ratio": "N/A"}
        result = check_data_quality(stock, info)
        assert result["quality_score"] < 100
        assert result["warning_count"] > 0


# ---------------------------------------------------------------------------
# storage_tools
# ---------------------------------------------------------------------------


class TestSaveAndLoadReport:
    def test_save_creates_file(self, tmp_path, monkeypatch):
        monkeypatch.setenv("OUTPUT_DIR", str(tmp_path))
        # Re-import to pick up the patched env var
        import importlib
        import tools.storage_tools as st
        importlib.reload(st)

        result = st.save_report("TEST", "# Hello\n\nContent here.")
        assert result["status"] == "saved"
        assert os.path.exists(result["file_path"])

    def test_load_returns_content(self, tmp_path, monkeypatch):
        monkeypatch.setenv("OUTPUT_DIR", str(tmp_path))
        import importlib
        import tools.storage_tools as st
        importlib.reload(st)

        save_result = st.save_report("TEST", "# Hello\n\nContent.")
        load_result = st.load_report(save_result["file_path"])
        assert load_result["status"] == "loaded"
        assert "Hello" in load_result["report"]

    def test_load_nonexistent_returns_error(self):
        result = load_report("/nonexistent/path/report.md")
        assert result["status"] == "error"
