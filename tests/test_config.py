from config import MARKETS


def test_expected_market_proxies_are_configured():
    assert set(MARKETS) == {"US30", "NASDAQ", "GOLD"}
    assert MARKETS["US30"].yahoo_symbol == "^DJI"
    assert MARKETS["NASDAQ"].yahoo_symbol == "^NDX"
    assert MARKETS["GOLD"].yahoo_symbol == "GC=F"
