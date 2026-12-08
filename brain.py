"""OpenRouter-powered DeepSeek analysis and response validation."""
from __future__ import annotations

import json
import re
from typing import Any

import requests

from config import settings
from prompting import SYSTEM_PROMPT, build_analysis_prompt

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
VALID_SIGNALS = {"BUY", "SELL", "WAIT"}
VALID_BIASES = {"BULLISH", "BEARISH", "NEUTRAL"}


class BrainError(RuntimeError):
    """Raised when the model cannot be reached or returns invalid output."""


def _extract_json(text: str) -> dict[str, Any]:
    """Parse a JSON object, tolerating a surrounding code fence or short preamble."""
    cleaned = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()
    cleaned = re.sub(r"^\x60\x60\x60(?:json)?\s*|\s*\x60\x60\x60$", "", cleaned, flags=re.IGNORECASE)
    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError:
        start, end = cleaned.find("{"), cleaned.rfind("}")
        if start < 0 or end <= start:
            raise BrainError("The model response did not contain a JSON object.")
        try:
            parsed = json.loads(cleaned[start : end + 1])
        except json.JSONDecodeError as exc:
            raise BrainError(f"Could not parse the model's JSON response: {exc}") from exc
    if not isinstance(parsed, dict):
        raise BrainError("The model response must be a JSON object.")
    return parsed


def validate_signal(payload: dict[str, Any]) -> dict[str, Any]:
    signal = str(payload.get("signal", "WAIT")).upper()
    bias = str(payload.get("bias", "NEUTRAL")).upper()
    if signal not in VALID_SIGNALS:
        signal = "WAIT"
    if bias not in VALID_BIASES:
        bias = "NEUTRAL"
    try:
        confidence = int(float(payload.get("confidence", 0)))
    except (TypeError, ValueError):
        confidence = 0
    confidence = max(0, min(100, confidence))

    def as_list(value: Any) -> list[str]:
        if not isinstance(value, list):
            return []
        return [str(item)[:300] for item in value[:8]]

    return {
        "signal": signal,
        "bias": bias,
        "confidence": confidence,
        "timeframe": str(payload.get("timeframe", "1h"))[:20],
        "summary": str(payload.get("summary", "No summary supplied."))[:1200],
        "supporting_factors": as_list(payload.get("supporting_factors")),
        "risk_factors": as_list(payload.get("risk_factors")),
        "invalidation_condition": str(payload.get("invalidation_condition", "Not specified."))[:500],
    }


def analyse_market(snapshot: dict[str, Any], headlines: list[dict[str, str]] | None = None) -> dict[str, Any]:
    if not settings.openrouter_api_key:
        raise BrainError("OPENROUTER_API_KEY is missing. Add it to your .env file.")

    headers = {
        "Authorization": f"Bearer {settings.openrouter_api_key}",
        "Content-Type": "application/json",
        "X-Title": settings.openrouter_app_name,
    }
    if settings.openrouter_site_url:
        headers["HTTP-Referer"] = settings.openrouter_site_url

    body = {
        "model": settings.openrouter_model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": build_analysis_prompt(snapshot, headlines or [])},
        ],
        "temperature": 0.2,
        "max_tokens": 1200,
    }
    try:
        response = requests.post(OPENROUTER_URL, headers=headers, json=body, timeout=90)
        response.raise_for_status()
        data = response.json()
        content = data["choices"][0]["message"]["content"]
        if isinstance(content, list):
            content = "\n".join(str(part.get("text", "")) for part in content if isinstance(part, dict))
        return validate_signal(_extract_json(str(content)))
    except requests.Timeout as exc:
        raise BrainError("OpenRouter request timed out. Try again later.") from exc
    except requests.RequestException as exc:
        detail = getattr(getattr(exc, "response", None), "text", "")
        raise BrainError(f"OpenRouter request failed: {exc}. {detail[:500]}") from exc
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        raise BrainError(f"Unexpected OpenRouter response format: {exc}") from exc
