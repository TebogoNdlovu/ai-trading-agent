import pandas as pd

from tools import add_indicators, calculate_rsi


def test_rsi_is_bounded_between_zero_and_100():
    close = pd.Series([100 + i for i in range(40)], dtype=float)
    rsi = calculate_rsi(close)
    valid = rsi.dropna()
    assert not valid.empty
    assert (valid >= 0).all()
    assert (valid <= 100).all()


def test_add_indicators_adds_expected_columns():
    index = pd.date_range("2026-01-01", periods=80, freq="h")
    close = pd.Series([100 + i * 0.2 + (i % 5) for i in range(80)], index=index)
    frame = pd.DataFrame(
        {"Open": close - 0.1, "High": close + 0.5, "Low": close - 0.5,
         "Close": close, "Volume": 1000},
        index=index,
    )
    result = add_indicators(frame)
    for column in ["EMA20", "EMA50", "RSI14", "MACD", "MACD_SIGNAL", "ATR14"]:
        assert column in result.columns
    assert result["EMA20"].notna().all()
