# bluffEngine

This is the private organizer benchmark agent, packaged exactly like a
submission. It has no evaluator dependency at runtime. `src/benchmark_agent.py`
speaks the structured Bluff protocol; `tools/benchmark.py` is the organizer-side
measurement harness and accepts `--bluff /path/to/Bluff`.

```bash
python -m pytest
python tools/benchmark.py --bluff /Users/pixel/Bluff --blocks 1
```
