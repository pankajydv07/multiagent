"""
Tools for the Report Agent.
Formats collected data and analysis into a structured Markdown report.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


def format_report_section(title: str, content: str, level: int = 2) -> str:
    """Format a single Markdown section with a heading and content.

    Args:
        title: Section heading text.
        content: Section body text.
        level: Markdown heading level (1–6, default 2).

    Returns:
        A Markdown-formatted section string.
    """
    prefix = "#" * max(1, min(level, 6))
    return f"{prefix} {title}\n\n{content}\n"


def build_stock_report(
    ticker: str,
    company_info: dict[str, Any],
    stock_data: dict[str, Any],
    analysis: dict[str, Any],
    news: dict[str, Any],
) -> dict[str, Any]:
    """Assemble a full Markdown stock analysis report from agent outputs.

    Args:
        ticker: Stock ticker symbol.
        company_info: Output from fetch_company_info().
        stock_data: Output from fetch_stock_data().
        analysis: Output from generate_technical_summary().
        news: Output from fetch_recent_news().

    Returns:
        Dictionary with 'report' (Markdown string) and 'generated_at' timestamp.
    """
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    company_name = company_info.get("company_name", ticker)

    lines: list[str] = [
        f"# Stock Analysis Report: {company_name} ({ticker.upper()})",
        f"\n*Generated: {now}*\n",
        "---",
    ]

    # Company overview
    overview = (
        f"**Sector:** {company_info.get('sector', 'N/A')}  \n"
        f"**Industry:** {company_info.get('industry', 'N/A')}  \n"
        f"**Country:** {company_info.get('country', 'N/A')}  \n"
        f"**Employees:** {company_info.get('employees', 'N/A')}  \n"
        f"**Market Cap:** {_format_market_cap(company_info.get('market_cap'))}  \n\n"
        f"{company_info.get('business_summary', '')}"
    )
    lines.append(format_report_section("Company Overview", overview))

    # Price snapshot
    price_snapshot = (
        f"| Metric | Value |\n"
        f"|--------|-------|\n"
        f"| Current Price | ${stock_data.get('current_price', 'N/A')} |\n"
        f"| Open Price | ${stock_data.get('open_price', 'N/A')} |\n"
        f"| Period High | ${stock_data.get('high', 'N/A')} |\n"
        f"| Period Low | ${stock_data.get('low', 'N/A')} |\n"
        f"| Price Change | {stock_data.get('price_change_pct', 'N/A')}% |\n"
        f"| Avg Volume | {stock_data.get('volume_avg', 'N/A'):,} |\n"
        f"| 52-Week High | ${company_info.get('52_week_high', 'N/A')} |\n"
        f"| 52-Week Low | ${company_info.get('52_week_low', 'N/A')} |\n"
    )
    lines.append(format_report_section("Price Snapshot", price_snapshot))

    # Fundamental metrics
    fundamentals = (
        f"| Metric | Value |\n"
        f"|--------|-------|\n"
        f"| P/E Ratio (Trailing) | {company_info.get('pe_ratio', 'N/A')} |\n"
        f"| P/E Ratio (Forward) | {company_info.get('forward_pe', 'N/A')} |\n"
        f"| Dividend Yield | {company_info.get('dividend_yield', 'N/A')} |\n"
        f"| Analyst Rating | {company_info.get('analyst_rating', 'N/A')} |\n"
    )
    lines.append(format_report_section("Fundamental Metrics", fundamentals))

    # Technical analysis
    tech_content = (
        f"**Sentiment:** {analysis.get('sentiment', 'N/A')}  \n"
        f"**Trend:** {analysis.get('trend', 'N/A')}  \n"
        f"**Risk Level:** {analysis.get('risk_level', 'N/A')}  \n\n"
        f"{analysis.get('summary', '')}"
    )
    lines.append(format_report_section("Technical Analysis", tech_content))

    # Recent news
    articles = news.get("articles", [])
    if articles:
        news_lines = ["| Date | Headline |", "|------|----------|"]
        for a in articles:
            title = a.get("title", "N/A").replace("|", "\\|")
            pub = str(a.get("published", ""))[:10]
            news_lines.append(f"| {pub} | {title} |")
        news_content = "\n".join(news_lines)
    else:
        news_content = "*No recent news available.*"
    lines.append(format_report_section("Recent News", news_content))

    # Disclaimer
    lines.append(
        format_report_section(
            "Disclaimer",
            "*This report is generated automatically for informational purposes only "
            "and does not constitute financial advice. Always conduct your own research "
            "before making investment decisions.*",
        )
    )

    report_md = "\n".join(lines)
    return {"report": report_md, "generated_at": now, "ticker": ticker.upper()}


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _format_market_cap(value: Any) -> str:
    """Return a human-readable market-cap string (e.g., '$2.5T', '$450B')."""
    if value is None or value == "N/A":
        return "N/A"
    try:
        v = float(value)
    except (TypeError, ValueError):
        return str(value)
    if v >= 1e12:
        return f"${v / 1e12:.2f}T"
    if v >= 1e9:
        return f"${v / 1e9:.2f}B"
    if v >= 1e6:
        return f"${v / 1e6:.2f}M"
    return f"${v:,.0f}"
