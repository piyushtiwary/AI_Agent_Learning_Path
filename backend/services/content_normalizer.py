from __future__ import annotations

import ast
import json
import re
from typing import Any


def parse_structured_value(value: Any) -> Any:
    """Best-effort parser for JSON/Python-literal payloads returned as strings."""
    if not isinstance(value, str):
        return value

    text = value.strip()
    if not text:
        return ""

    if text[0] not in "[{" or text[-1] not in "]}":
        return text

    try:
        return json.loads(text)
    except Exception:
        pass

    try:
        parsed = ast.literal_eval(text)
        return parsed
    except Exception:
        return text


def normalize_content(value: Any) -> Any:
    parsed = parse_structured_value(value)

    if isinstance(parsed, list):
        return [normalize_content(item) for item in parsed]
    if isinstance(parsed, dict):
        return {str(key): normalize_content(item) for key, item in parsed.items()}
    return parsed


def ensure_list(value: Any) -> list[Any]:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def normalize_module_name(name: str) -> str:
    stripped = name.strip()
    return re.sub(r"^Module\s+\d+\s*:\s*", "", stripped, flags=re.IGNORECASE)
