import json

from memory import SignalMemory


def test_signal_memory_saves_and_loads_records(tmp_path):
    history = SignalMemory(tmp_path / "history.json")
    saved = history.save("GOLD", {"latest_price": 2000}, {"signal": "WAIT"})

    loaded = history.load()
    assert len(loaded) == 1
    assert loaded[0]["market"] == "GOLD"
    assert loaded[0]["signal"]["signal"] == "WAIT"
    assert saved["market"] == "GOLD"


def test_signal_memory_handles_missing_or_invalid_file(tmp_path):
    path = tmp_path / "history.json"
    history = SignalMemory(path)
    assert history.load() == []
    path.write_text("{invalid", encoding="utf-8")
    assert history.load() == []
