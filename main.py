"""
Main entry point for the Multi-Agent Stock Analysis System.

Usage:
    python main.py                        # interactive mode
    python main.py --ticker AAPL          # analyse a single ticker non-interactively
    python main.py --ticker AAPL --period 3mo
"""

from __future__ import annotations

import argparse
import asyncio
import os
import sys

from dotenv import load_dotenv

load_dotenv()

# Validate required environment variable early.
if not os.getenv("GOOGLE_API_KEY"):
    sys.exit(
        "ERROR: GOOGLE_API_KEY environment variable is not set.\n"
        "Copy .env.example to .env and add your Google AI API key."
    )

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types as genai_types

from agents.orchestrator import orchestrator


async def run_analysis(user_message: str, session_id: str = "default") -> str:
    """Run the orchestrator with a user message and return the final response text.

    Args:
        user_message: The natural-language goal from the user.
        session_id: Unique session identifier for this conversation.

    Returns:
        The final text response from the orchestrator.
    """
    session_service = InMemorySessionService()
    await session_service.create_session(
        app_name="multiagent_stock_analysis",
        user_id="user",
        session_id=session_id,
    )

    runner = Runner(
        agent=orchestrator,
        app_name="multiagent_stock_analysis",
        session_service=session_service,
    )

    content = genai_types.Content(
        role="user",
        parts=[genai_types.Part(text=user_message)],
    )

    final_response = ""
    async for event in runner.run_async(
        user_id="user",
        session_id=session_id,
        new_message=content,
    ):
        if event.is_final_response() and event.content and event.content.parts:
            final_response = "".join(
                p.text for p in event.content.parts if hasattr(p, "text") and p.text
            )

    return final_response


def _build_message(ticker: str, period: str) -> str:
    return (
        f"Please produce a complete stock analysis report for {ticker.upper()} "
        f"using a {period} historical window."
    )


async def _interactive_loop() -> None:
    """Simple read-eval-print loop for interactive use."""
    print("=" * 60)
    print("  Multi-Agent Stock Analysis System  (Google ADK)")
    print("=" * 60)
    print("Type a goal such as:  Analyse AAPL  or  Build a report for MSFT")
    print("Type 'quit' or 'exit' to stop.\n")

    session_counter = 0
    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue
        if user_input.lower() in {"quit", "exit"}:
            print("Goodbye!")
            break

        session_counter += 1
        session_id = f"session_{session_counter}"
        print("\n[Orchestrator is working…]\n")
        response = await run_analysis(user_input, session_id=session_id)
        print(f"Orchestrator:\n{response}\n")
        print("-" * 60)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Multi-Agent Stock Analysis System powered by Google ADK"
    )
    parser.add_argument("--ticker", type=str, help="Stock ticker symbol to analyse (e.g. AAPL)")
    parser.add_argument(
        "--period",
        type=str,
        default="1mo",
        choices=["1d", "5d", "1mo", "3mo", "6mo", "1y"],
        help="Historical data period (default: 1mo)",
    )
    args = parser.parse_args()

    if args.ticker:
        message = _build_message(args.ticker, args.period)
        print(f"Running analysis for {args.ticker.upper()} ({args.period})…\n")
        result = asyncio.run(run_analysis(message))
        print(result)
    else:
        asyncio.run(_interactive_loop())


if __name__ == "__main__":
    main()
