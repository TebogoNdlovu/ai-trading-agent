# AI Trading Agent

An open-source, research-only AI market-analysis agent for **US30, NASDAQ-100 and Gold**. It downloads market history, calculates technical indicators, optionally gathers recent headlines, and asks a DeepSeek model through OpenRouter to produce a structured directional research signal (BUY, SELL or WAIT).

> **Important:** This is an early work in progress. Signals are experimental research outputs, not financial advice or instructions to trade. The agent does not connect to a broker, place orders, or manage money. Do not rely on model-generated signals without independent verification and testing.

## Markets and data limitations

The default Yahoo Finance mappings are proxies, not your broker's CFD feed:

| Agent market | Yahoo Finance symbol | What the data represents |
|---|---|---|
| US30 | `^DJI` | Dow Jones Industrial Average index |
| NASDAQ | `^NDX` | Nasdaq-100 index |
| GOLD | `GC=F` | COMEX gold futures |

Prices, trading hours, spreads and candles can differ from a broker's US30, NAS100 or XAUUSD CFD. Yahoo Finance data can be delayed, incomplete or unavailable. Symbols are configurable in config.py.

## Current features

- Yahoo Finance history retrieval through yfinance.
- EMA 20/50, RSI 14, MACD and ATR 14 indicators.
- Recent 20-bar high/low context.
- Optional Google News RSS headlines as supplementary context.
- DeepSeek R1 Distill Qwen 32B analysis through OpenRouter.
- Defensive JSON parsing and output validation. Invalid model outputs are downgraded to WAIT.
- Local JSON signal history in data/signal_history.json.
- Optional Telegram notification helper (not yet wired into the main CLI).
- PostgreSQL schema scaffold for a future Neon adapter (not currently connected).
- Unit tests and GitHub Actions test workflow.

## Requirements

- Windows 10/11, macOS or Linux.
- Python 3.11 or newer.
- An OpenRouter API key for AI analysis.
- Internet access for market data, headlines and OpenRouter.

## Setup on Windows (VS Code)

In PowerShell, from the project folder:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

If PowerShell blocks virtual-environment activation, use:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Edit .env and set your OpenRouter API key:

```dotenv
OPENROUTER_API_KEY=your_real_key_here
OPENROUTER_MODEL=deepseek/deepseek-r1-distill-qwen-32b
```

Keep .env private. The .gitignore excludes it. Never paste API keys into source files, screenshots, issues or commits.

## Run the agent

Analyse all three markets (default 60 days of hourly candles):

```powershell
python main.py
```

Analyse one market:

```powershell
python main.py --market GOLD
python main.py --market US30
python main.py --market NASDAQ
```

Fetch market data and indicators without calling the AI API:

```powershell
python main.py --market US30 --no-ai
```

Skip news retrieval:

```powershell
python main.py --no-news
```

The first run creates data/signal_history.json. This local runtime history is excluded from Git.

## Tests

```powershell
pytest -q
```

Tests cover indicator calculations, model-response parsing, signal validation, configuration and local history. Passing tests do not prove profitability or live data accuracy.

## Project structure

```text
ai-trading-agent/
├── brain.py                 # OpenRouter / DeepSeek analysis
├── config.py                # Settings and instrument mappings
├── main.py                  # CLI entry point
├── memory.py                # Local JSON signal history
├── news.py                  # Optional Google News RSS headlines
├── prompting.py             # AI instructions and input formatting
├── tools.py                 # Yahoo data and technical indicators
├── integrations/telegram.py # Optional notification helper
├── database/schema.sql      # Future Neon/PostgreSQL schema
├── tests/
├── .env.example
├── .gitignore
└── requirements.txt
```

## Roadmap

- [ ] Verify provider symbols and candle alignment against the intended broker feed.
- [ ] Add a configurable market-data adapter.
- [ ] Add backtesting with transaction costs and out-of-sample evaluation.
- [ ] Add signal outcome tracking and performance metrics.
- [ ] Add optional Neon PostgreSQL persistence.
- [ ] Connect Telegram delivery and feedback to the CLI.
- [ ] Improve news-source attribution and duplicate filtering.

## Data, privacy and security

In AI mode, market snapshots and selected headlines are sent to OpenRouter. News headlines are retrieved from Google News RSS. Do not add secrets, personal data or broker credentials to the repository. Review local history before sharing it.

## License

MIT. See LICENSE.
