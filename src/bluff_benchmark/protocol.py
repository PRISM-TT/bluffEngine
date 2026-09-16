from __future__ import annotations

import json
from typing import Any

PROTOCOL_VERSION = "1.0"
RULESET_VERSION = "triad-bluff-v1"
MAX_PROTOCOL_LINE = 4 * 1024 * 1024
MAX_CHECKPOINT = 1024 * 1024


def dumps_line(value: dict[str, Any]) -> str:
    raw = json.dumps(value, separators=(",", ":"), allow_nan=False)
    if len(raw.encode()) > MAX_PROTOCOL_LINE:
        raise ValueError("protocol message exceeds line limit")
    return raw


def parse_line(value: str) -> dict[str, Any]:
    parsed = json.loads(value)
    if not isinstance(parsed, dict):
        raise TypeError("message must be an object")
    return parsed
