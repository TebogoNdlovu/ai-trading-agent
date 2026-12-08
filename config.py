"""Project configuration and market symbol mappings."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent
load_dotenv(ROOT_DIR / ".env")


@dataclass(frozen=True)
class Market:
    key: str
    name: str
    yahoo_symbol: str
    description: str


MARKETS: dict[str, Market] = {
    # Yahoo Finance proxies, not broker-specific CFD quotes.
    "US30": Market("US30", "Dow Jones Industrial Average", "^DJI", "Dow Jones index proxy"),
    "NASDAQ": Market("NASDAQ", "Nasdaq-100", "^NDX", "Nasdaq-100 index proxy"),
    "GOLD": Market("GOLD", "COMEX Gold Futures", "GC=F", "Front-month gold futures proxy"),
}


@dataclass(frozen=True)
class Settings:
    openrouter_api_key: str = os.getenv("OPENROUTER_API_KEY", "")
    openrouter_model: str = os.getenv(
        "OPENROUTER_MODEL", "deepseek/deepseek-r1-distill-qwen-32b"
    )
    openrouter_site_url: str = os.getenv("OPENROUTER_SITE_URL", "")
    openrouter_app_name: str = os.getenv("OPENROUTER_APP_NAME", "Open Source AI Trading Agent")
    data_period: str = os.getenv("DATA_PERIOD", "60d")
    data_interval: str = os.getenv("DATA_INTERVAL", "1h")
    history_file: Path = ROOT_DIR / os.getenv("HISTORY_FILE", "data/signal_history.json")
    news_enabled: bool = os.getenv("NEWS_ENABLED", "true").lower() in {"1", "true", "yes"}
    telegram_bot_token: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
    telegram_chat_id: str = os.getenv("TELEGRAM_CHAT_ID", "")


settings = Settings()
