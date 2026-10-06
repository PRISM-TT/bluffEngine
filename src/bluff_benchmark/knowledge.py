"""Only sound public knowledge is used; accepted claims stay uncertain."""

from __future__ import annotations

from .cards import count_rank


def claim_is_impossible(observation: dict, claim: dict) -> bool:
    held = count_rank(observation.get("hand", []), claim.get("claimed_rank"))
    return int(claim.get("count", 0)) > 4 * observation.get("game_config", {}).get("decks", 1) - held


def revealed_batch_history(observation: dict) -> list[dict]:
    return [event for event in observation.get("public_history", []) if event.get("type") == "challenge_resolved"]
