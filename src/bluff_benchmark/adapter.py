from __future__ import annotations

import sys
from collections.abc import Callable
from typing import Any

from .protocol import dumps_line, parse_line


def run_agent(select_action: Callable[[dict[str, Any], Any], tuple[dict[str, Any], Any]]) -> None:
    checkpoint: Any = None
    for raw in sys.stdin:
        if not raw.strip():
            continue
        try:
            message = parse_line(raw)
        except ValueError:
            continue
        if message.get("type") == "initialize":
            checkpoint = None
            print(dumps_line({"type":"ready","request_id":message["request_id"],"agent_state":None}), flush=True)
        elif message.get("type") == "act":
            action, next_state = select_action(message["observation"], message.get("agent_state", checkpoint))
            checkpoint = next_state if next_state is not None else checkpoint
            print(dumps_line({"type":"action","request_id":message["request_id"],"action":action,"agent_state":next_state}), flush=True)
        elif message.get("type") == "game_over":
            print(dumps_line({"type":"done","request_id":message["request_id"]}), flush=True)
            return
