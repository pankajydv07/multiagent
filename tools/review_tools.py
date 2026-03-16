"""
Tools for the Review Agent.
Validates report completeness and flags potential issues.
"""

from __future__ import annotations

import re
from typing import Any


_REQUIRED_SECTIONS = [
    "Company Overview",
    "Price Snapshot",
    "Fundamental Metrics",
    "Technical Analysis",
    "Recent News",
    "Disclaimer",
]


def validate_report(report: str) -> dict[str, Any]:
    """Check that a Markdown stock report contains all required sections.

    Args:
        report: Full Markdown report string to validate.

    Returns:
        Dictionary with is_valid flag, missing_sections list, and a message.
    """
    if not report or not report.strip():
        return {
            "is_valid": False,
            "missing_sections": _REQUIRED_SECTIONS,
            "message": "Report is empty.",
        }

    missing = [sec for sec in _REQUIRED_SECTIONS if sec not in report]
    is_valid = len(missing) == 0
    message = "Report passed all validation checks." if is_valid else f"Missing sections: {', '.join(missing)}."

    return {
        "is_valid": is_valid,
        "missing_sections": missing,
        "sections_found": [s for s in _REQUIRED_SECTIONS if s in report],
        "message": message,
    }


def check_data_quality(stock_data: dict[str, Any], company_info: dict[str, Any]) -> dict[str, Any]:
    """Assess the quality and completeness of the raw data used in the report.

    Args:
        stock_data: Output from fetch_stock_data().
        company_info: Output from fetch_company_info().

    Returns:
        Dictionary with quality_score (0–100), warnings list, and status.
    """
    warnings: list[str] = []
    score = 100

    # Stock data checks
    if stock_data.get("error"):
        warnings.append(f"Stock data error: {stock_data['error']}")
        score -= 40

    if stock_data.get("data_points", 0) < 5:
        warnings.append("Very few historical data points available (< 5).")
        score -= 10

    if stock_data.get("price_change_pct") is None:
        warnings.append("Price change percentage is missing.")
        score -= 5

    # Company info checks
    if company_info.get("error"):
        warnings.append(f"Company info error: {company_info['error']}")
        score -= 30

    for field in ["company_name", "sector", "pe_ratio"]:
        if company_info.get(field) in (None, "N/A", ""):
            warnings.append(f"Company field '{field}' is missing or N/A.")
            score -= 5

    score = max(0, score)

    if score >= 80:
        status = "Good"
    elif score >= 50:
        status = "Fair"
    else:
        status = "Poor"

    return {
        "quality_score": score,
        "status": status,
        "warnings": warnings,
        "warning_count": len(warnings),
    }
