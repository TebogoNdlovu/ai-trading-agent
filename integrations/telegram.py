"""Optional Telegram notification integration."""
from __future__ import annotations

import requests

from config import settings


def send_telegram_message(message: str) -> bool:
    """Send a message when Telegram credentials are configured."""
    if not settings.telegram_bot_token or not settings.telegram_chat_id:
        return False
    url = f"https://api.telegram.org/bot{settings.telegram_bot_token}/sendMessage"
    response = requests.post(
        url,
        json={"chat_id": settings.telegram_chat_id, "text": message[:4000]},
        timeout=20,
    )
    response.raise_for_status()
    return True
