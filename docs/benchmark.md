# Benchmark harness

The benchmark agent is packaged like a participant and communicates only via
the public Bluff wire contract. Organizer benchmark tools may import
`triad_bluff` from the bundled local evaluator (`--bluff` optionally overrides it); the agent runtime
does not.
