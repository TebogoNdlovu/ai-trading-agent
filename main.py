"""Command-line entry point for the AI Trading Agent (signal research only)."""
from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from brain import BrainError, analyse_market
from config import MARKETS, settings
from memory import SignalMemory
from tools import MarketDataError, fetch_market_snapshot


def format_signal(market: str, snapshot: dict[str, Any], signal: dict[str, Any]) -> str:
    factors = "\n".join(f"  - {item}" for item in signal["supporting_factors"]) or "  - None supplied"
    risks = "\n".join(f"  - {item}" for item in signal["risk_factors"]) or "  - None supplied"
    return (
        f"\n{'=' * 68}\n{market} | {snapshot['instrument_name']}\n"
        f"Data: {snapshot['provider_symbol']} | {snapshot['interval']} | last bar: {snapshot['last_bar_time']}\n"
        f"Proxy: {snapshot['provider_proxy_note']}\n"
        f"Last price: {snapshot['latest_price']} | RSI(14): {snapshot['rsi14']} | ATR(14): {snapshot['atr14']}\n"
        f"EMA trend: {snapshot['trend_ema']} | MACD: {snapshot['macd_state']}\n\n"
        f"RESEARCH SIGNAL: {signal['signal']} | Bias: {signal['bias']} | Confidence: {signal['confidence']}%\n"
        f"Timeframe: {signal['timeframe']}\n{signal['summary']}\n\n"
        f"Supporting factors:\n{factors}\n\nRisk factors:\n{risks}\n\n"
        f"Invalidation condition: {signal['invalidation_condition']}\n"
        "NOTE: Research output only. Not a broker quote, trade instruction, or guarantee.\n"
    )


def run_market(market: str, period: str, interval: str, no_ai: bool, include_news: bool) -> int:
    try:
        snapshot = fetch_market_snapshot(market, period=period, interval=interval)
    except MarketDataError as exc:
        print(f"[DATA ERROR] {exc}", file=sys.stderr)
        return 1

    headlines: list[dict[str, str]] = []
    if include_news and settings.news_enabled:
        try:
            from news import fetch_headlines
            headlines = fetch_headlines(market)
        except Exception as exc:
            print(f"[NEWS WARNING] Could not retrieve headlines: {exc}", file=sys.stderr)

    if no_ai:
        signal = {
            "signal": "WAIT",
            "bias": snapshot["trend_ema"],
            "confidence": 0,
            "timeframe": interval,
            "summary": "AI analysis skipped. This run only retrieved market data and indicators.",
            "supporting_factors": [],
            "risk_factors": ["No AI assessment was performed."],
            "invalidation_condition": "Not assessed.",
        }
    else:
        try:
            signal = analyse_market(snapshot, headlines)
        except BrainError as exc:
            print(f"[AI ERROR] {exc}", file=sys.stderr)
            return 2

    print(format_signal(market, snapshot, signal))
    if headlines:
        print("Recent headlines (unverified RSS titles; check original sources):")
        for item in headlines:
            print(f"  - {item['published']} | {item['title']} | {item['link']}")
    SignalMemory().save(market, snapshot, signal)
    return 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate AI-assisted market research signals.")
    parser.add_argument("--market", choices=["all", *sorted(MARKETS)], default="all",
                        help="Market to analyse (default: all).")
    parser.add_argument("--period", default=settings.data_period,
                        help="Yahoo Finance history period, e.g. 60d or 6mo.")
    parser.add_argument("--interval", default=settings.data_interval,
                        help="Yahoo Finance interval, e.g. 1h or 1d.")
    parser.add_argument("--no-ai", action="store_true",
                        help="Fetch data and indicators without calling OpenRouter.")
    parser.add_argument("--no-news", action="store_true",
                        help="Skip supplemental news headlines.")
    parser.add_argument("--json", action="store_true",
                        help="Print configured market mappings as JSON and exit.")
    args = parser.parse_args()
    if args.json:
        print(json.dumps({key: market.__dict__ for key, market in MARKETS.items()}, indent=2))
        raise SystemExit(0)
    return args


def main() -> int:
    args = parse_args()
    markets = list(MARKETS) if args.market == "all" else [args.market]
    exit_code = 0
    for market in markets:
        code = run_market(market, args.period, args.interval, args.no_ai, not args.no_news)
        exit_code = max(exit_code, code)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
