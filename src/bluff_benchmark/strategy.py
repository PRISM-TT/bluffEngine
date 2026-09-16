"""Transparent benchmark policy: shed groups, challenge impossible claims,
and take a measured challenge when the pile is large and support is weak."""

from __future__ import annotations

import random
from collections import defaultdict
from typing import Any

from .cards import RANKS
from .knowledge import claim_is_impossible


class BenchmarkPolicy:
    def __init__(self, seed: int = 0) -> None:
        self.rng = random.Random(seed)

    def select(self, observation: dict[str, Any], state: Any = None) -> tuple[dict[str, Any], Any]:
        state = dict(state or {})
        counter = int(state.get("counter", 0))
        state["counter"] = counter + 1
        if observation["phase"] == "CHALLENGE":
            claim = observation.get("pending_claim") or {}
            if claim_is_impossible(observation, claim):
                return {"type": "challenge"}, state
            held = sum(card["rank"] == claim.get("claimed_rank") for card in observation.get("hand", []))
            uncertain = observation.get("pile_size", 0) >= 10 and held == 0
            return ({"type": "challenge"} if uncertain and self.rng.random() < 0.30 else {"type": "accept"}), state
        groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for card in observation.get("hand", []):
            groups[card["rank"]].append(card)
        rank, group = max(groups.items(), key=lambda item: (len(item[1]), RANKS.index(item[0])))
        # Occasionally bluff with a safe one-card shed; this keeps the benchmark
        # from being a purely truthful opponent while remaining reproducible.
        if len(group) == 1 and self.rng.random() < 0.20:
            rank = self.rng.choice(RANKS)
        return {"type":"place","card_refs":[card["card_ref"] for card in group[:4]],"claimed_rank":rank}, state


def select_action(observation: dict[str, Any], state: Any = None):
    if not isinstance(state, dict) or "rng_seed" not in state:
        state = {"rng_seed": 7}
    policy = BenchmarkPolicy(int(state["rng_seed"]) + int(state.get("counter", 0)))
    return policy.select(observation, state)
