#!/usr/bin/env python3
"""Runnable private benchmark submission."""

from bluff_benchmark.adapter import run_agent
from bluff_benchmark.strategy import select_action

if __name__ == "__main__":
    run_agent(select_action)
