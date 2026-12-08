"""Lightweight market-headline retrieval through Google News RSS."""
from __future__ import annotations

from urllib.parse import quote_plus

QUERIES = {
    "US30": "Dow Jones industrial average stock market",
    "NASDAQ": "Nasdaq 100 technology stocks market",
    "GOLD": "gold futures XAU gold market",
}


def fetch_headlines(market_key: str, limit: int = 5) -> list[dict[str, str]]:
    query = QUERIES.get(market_key.upper())
    if not query:
        return []
    url = (
        "https://news.google.com/rss/search?q="
        + quote_plus(query)
        + "&hl=en-US&gl=US&ceid=US:en"
    )
    import feedparser
    feed = feedparser.parse(url)
    headlines: list[dict[str, str]] = []
    for entry in feed.entries[:limit]:
        headlines.append({
            "title": str(getattr(entry, "title", ""))[:400],
            "published": str(getattr(entry, "published", ""))[:100],
            "link": str(getattr(entry, "link", ""))[:1000],
            "source": "Google News RSS results; verify original reporting before relying on it",
        })
    return headlines
