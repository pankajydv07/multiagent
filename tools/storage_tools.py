"""
Storage tools shared across agents.
Saves final outputs to disk (and optionally Redis / PostgreSQL).
"""

from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from typing import Any


_OUTPUT_DIR = os.getenv("OUTPUT_DIR", "outputs")


def save_report(ticker: str, report: str, metadata: dict[str, Any] | None = None) -> dict[str, Any]:
    """Persist a Markdown stock report to the outputs directory.

    Args:
        ticker: Stock ticker symbol used to name the output file.
        report: Full Markdown report string.
        metadata: Optional metadata dict to save alongside the report.

    Returns:
        Dictionary with file_path, status, and timestamp.
    """
    os.makedirs(_OUTPUT_DIR, exist_ok=True)

    safe_ticker = re.sub(r"[^A-Za-z0-9_-]", "_", ticker.upper())
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    filename = f"{safe_ticker}_report_{timestamp}.md"
    filepath = os.path.join(_OUTPUT_DIR, filename)

    try:
        with open(filepath, "w", encoding="utf-8") as fh:
            fh.write(report)

        if metadata:
            meta_path = filepath.replace(".md", "_meta.json")
            with open(meta_path, "w", encoding="utf-8") as fh:
                json.dump(metadata, fh, indent=2, default=str)

        return {
            "status": "saved",
            "file_path": filepath,
            "timestamp": timestamp,
        }
    except OSError as exc:
        return {"status": "error", "error": str(exc)}


def load_report(file_path: str) -> dict[str, Any]:
    """Load a previously saved Markdown report from disk.

    Args:
        file_path: Path to the .md report file.

    Returns:
        Dictionary with report content or an error message.
    """
    try:
        with open(file_path, encoding="utf-8") as fh:
            content = fh.read()
        return {"status": "loaded", "report": content, "file_path": file_path}
    except OSError as exc:
        return {"status": "error", "error": str(exc)}
