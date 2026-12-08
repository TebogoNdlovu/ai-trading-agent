from brain import _extract_json, validate_signal


def test_extract_json_from_code_fence():
    parsed = _extract_json('' '```json\n{"signal":"BUY","confidence":73}\n```' '')
    assert parsed["signal"] == "BUY"


def test_validate_signal_clamps_bad_values_safely():
    result = validate_signal({"signal": "MOON", "bias": "SIDEWAYS", "confidence": 500})
    assert result["signal"] == "WAIT"
    assert result["bias"] == "NEUTRAL"
    assert result["confidence"] == 100
