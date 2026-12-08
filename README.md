# AI Trading Agent

This repository is an experimental, research-only AI market-analysis agent for US30, NASDAQ-100, and Gold. It retrieves market data, calculates technical indicators, optionally gathers news headlines, and uses DeepSeek through OpenRouter to produce structured BUY, SELL, or WAIT research signals.

**No broker integration or order execution is included.** Signals are experimental and are not financial advice or instructions to trade. See the full project documentation and limitations below as additional files are added.

## Status

Early development prototype. Data-provider mappings are proxies, not broker CFD quotes. See `config.py` and the project documentation for details.
