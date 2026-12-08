"""Market-data retrieval and indicator calculations."""
from __future__ import annotations

from typing import Any

import pandas as pd
from config import MARKETS, settings


class MarketDataError(RuntimeError):
    """Raised when a market-data provider returns no usable data."""


def calculate_rsi(close: pd.Series, period: int = 14) -> pd.Series:
    delta = close.diff()
    gain = delta.clip(lower=0).ewm(alpha=1 / period, min_periods=period, adjust=False).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1 / period, min_periods=period, adjust=False).mean()
    relative_strength = gain / loss.replace(0, float("nan"))
    rsi = 100 - (100 / (1 + relative_strength))
    rsi = rsi.mask((loss == 0) & (gain > 0), 100)
    rsi = rsi.mask((loss == 0) & (gain == 0), 50)
    return rsi


def add_indicators(frame: pd.DataFrame) -> pd.DataFrame:
    required = {"Open", "High", "Low", "Close"}
    if frame.empty or not required.issubset(frame.columns):
        raise MarketDataError(f"Price history is empty or missing columns: {sorted(required)}")
    result = frame.copy()
    close = result["Close"].astype(float)
    result["EMA20"] = close.ewm(span=20, adjust=False).mean()
    result["EMA50"] = close.ewm(span=50, adjust=False).mean()
    result["RSI14"] = calculate_rsi(close, 14)
    fast = close.ewm(span=12, adjust=False).mean()
    slow = close.ewm(span=26, adjust=False).mean()
    result["MACD"] = fast - slow
    result["MACD_SIGNAL"] = result["MACD"].ewm(span=9, adjust=False).mean()
    high = result["High"].astype(float)
    low = result["Low"].astype(float)
    previous_close = close.shift(1)
    true_range = pd.concat(
        [(high - low), (high - previous_close).abs(), (low - previous_close).abs()], axis=1
    ).max(axis=1)
    result["ATR14"] = true_range.ewm(alpha=1 / 14, min_periods=14, adjust=False).mean()
    return result


def fetch_market_snapshot(
    market_key: str, period: str | None = None, interval: str | None = None
) -> dict[str, Any]:
    key = market_key.upper()
    if key not in MARKETS:
        raise MarketDataError(f"Unknown market '{market_key}'. Choose from: {', '.join(MARKETS)}")
    market = MARKETS[key]
    selected_period = period or settings.data_period
    selected_interval = interval or settings.data_interval
    try:
        import yfinance as yf
        frame = yf.Ticker(market.yahoo_symbol).history(
            period=selected_period, interval=selected_interval, auto_adjust=True
        )
    except Exception as exc:
        raise MarketDataError(f"Could not download {key} data: {exc}") from exc
    if frame is None or frame.empty:
        raise MarketDataError(
            f"No Yahoo Finance data returned for {key} ({market.yahoo_symbol}). "
            "The provider may be temporarily unavailable or the requested interval unsupported."
        )

    calculated = add_indicators(frame).dropna(subset=["EMA20", "EMA50", "RSI14", "ATR14"])
    if calculated.empty:
        raise MarketDataError(f"Not enough {key} history to calculate indicators.")
    latest = calculated.iloc[-1]
    recent = calculated.tail(20)
    close = float(latest["Close"])
    ema20, ema50 = float(latest["EMA20"]), float(latest["EMA50"])
    macd, macd_signal = float(latest["MACD"]), float(latest["MACD_SIGNAL"])
    return {
        "market": key,
        "instrument_name": market.name,
        "provider": "Yahoo Finance via yfinance",
        "provider_symbol": market.yahoo_symbol,
        "provider_proxy_note": market.description,
        "interval": selected_interval,
        "period": selected_period,
        "last_bar_time": str(calculated.index[-1]),
        "bars_available": int(len(calculated)),
        "latest_price": round(close, 5),
        "ema20": round(ema20, 5),
        "ema50": round(ema50, 5),
        "rsi14": round(float(latest["RSI14"]), 2),
        "macd": round(macd, 6),
        "macd_signal": round(macd_signal, 6),
        "atr14": round(float(latest["ATR14"]), 5),
        "recent_20_bar_high": round(float(recent["High"].max()), 5),
        "recent_20_bar_low": round(float(recent["Low"].min()), 5),
        "trend_ema": "BULLISH" if ema20 > ema50 else "BEARISH" if ema20 < ema50 else "NEUTRAL",
        "macd_state": "BULLISH" if macd > macd_signal else "BEARISH" if macd < macd_signal else "NEUTRAL",
    }
