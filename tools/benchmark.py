#!/usr/bin/env python3
"""Run reproducible four-seat rotation blocks against the private agent."""

from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--bluff", default=str(Path(__file__).resolve().parents[1] / "local_evaluator"), help="optional Bluff checkout override (default: bundled evaluator)")
    parser.add_argument("--blocks", type=int, default=1)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--max-turns", type=int, default=300)
    parser.add_argument("--report", type=Path, default=Path("reports/benchmark.json"))
    parser.add_argument("--no-tables", action="store_true", help="skip fast in-process baseline tables")
    parser.add_argument("--persistent-agents", action="store_true", help="reuse one agent process per seat across benchmark games")
    args = parser.parse_args()
    bluff = Path(args.bluff).resolve()
    sys.path.insert(0, str(bluff / "src"))
    from triad_bluff import GameConfig
    from triad_bluff.baselines import (
        AggressiveChallengeAgent,
        ConservativeAgent,
        HeuristicAgent,
        RandomAgent,
        TruthfulAgent,
    )
    from triad_bluff.local_runner import PersistentAgentPool, run_commands

    agent = Path(__file__).resolve().parents[1] / "src" / "benchmark_agent.py"
    persistent_pool = PersistentAgentPool() if args.persistent_agents else None
    rows = []

    def metrics(result, label: str, elapsed: float) -> dict:
        outcome = result.outcome
        resolved = [event for event in result.state.public_history if event["type"] == "challenge_resolved"]
        pickups = [event for event in result.state.public_history if event["type"] == "pickup"]
        return {
            "table": label,
            "placements": outcome.placements,
            "points": outcome.points,
            "reason": outcome.reason,
            "turns": result.state.turn_count,
            "claims": sum(event["type"] == "claim" for event in result.state.public_history),
            "challenge_resolutions": len(resolved),
            "truthful_challenges": sum(event.get("truthful", False) for event in resolved),
            "pickups": len(pickups),
            "fallbacks": sum(result.fallbacks.values()),
            "elapsed_ms": elapsed * 1000.0,
        }
    try:
        for block in range(args.blocks):
            for rotation in range(4):
                commands = {seat: [sys.executable, str(agent)] for seat in range(4)}
                result = run_commands(commands, args.seed + block, GameConfig(args.max_turns), game_id=f"bench-b{block}-r{rotation}", persistent_pool=persistent_pool)
                resolved = [event for event in result.state.public_history if event["type"] == "challenge_resolved"]
                rows.append({"block": block, "rotation": rotation, "seed": args.seed + block,
                             "outcome": result.state.outcome.to_dict() if result.state.outcome else None,
                             "fallbacks": result.fallbacks, "faults": result.faults,
                             "latencies": {str(k): v for k, v in result.latencies.items()},
                             "claims": sum(event["type"] == "claim" for event in result.state.public_history),
                             "challenge_resolutions": len(resolved),
                             "pickups": sum(event["type"] == "pickup" for event in result.state.public_history)})
    finally:
        if persistent_pool is not None:
            persistent_pool.close()

    baseline_tables: dict[str, list[dict]] = {}
    if not args.no_tables:
        factories = {
            "random": lambda seed: [RandomAgent(seed + seat) for seat in range(4)],
            "truthful": lambda seed: [TruthfulAgent() for _ in range(4)],
            "aggressive": lambda seed: [AggressiveChallengeAgent(seed + seat) for seat in range(4)],
            "conservative": lambda seed: [ConservativeAgent() for _ in range(4)],
            "mixed": lambda seed: [HeuristicAgent(seed + seat) if seat % 2 == 0 else TruthfulAgent() for seat in range(4)],
        }
        for label, factory in factories.items():
            baseline_tables[label] = []
            for block in range(max(1, args.blocks)):
                started = time.monotonic()
                from triad_bluff.simulator import run_game
                baseline = run_game(args.seed + block, factory(args.seed + block), GameConfig(args.max_turns), f"baseline-{label}-{block}")
                baseline_tables[label].append(metrics(baseline, label, time.monotonic() - started))

    summary = {
        label: {
            "games": len(items),
            "mean_points_per_seat": statistics.fmean(
                point for item in items for point in item["points"].values()
            ) if items else 0.0,
            "mean_turns": statistics.fmean(item["turns"] for item in items) if items else 0.0,
            "mean_challenges": statistics.fmean(item["challenge_resolutions"] for item in items) if items else 0.0,
            "mean_pickups": statistics.fmean(item["pickups"] for item in items) if items else 0.0,
            "fallbacks": sum(item["fallbacks"] for item in items),
        }
        for label, items in baseline_tables.items()
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps({"ruleset":"triad-bluff-v1","rows":rows,
                                       "baseline_tables": baseline_tables, "summary": summary,
                                       "local_evaluator": (json.loads((bluff / "VENDOR.json").read_text()) if (bluff / "VENDOR.json").exists() else None)}, indent=2) + "\n")
    print(args.report)
    if any(sum(row["fallbacks"].values()) or row["faults"] for row in rows):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
