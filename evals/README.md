# Evaluations

This directory contains a small harness for loop-engineering measurement.

## Current fixture

`fixtures/tasks.yaml` is synthetic smoke data. It validates the reporting pipeline and metric definitions; it is not a claim that a model improved.

## Real benchmark protocol

1. Choose fixed tasks.
2. Run baseline and loop-skill modes in fresh sessions.
3. Use the same model, toolsets, repo state, and time budget.
4. Record real outcomes: verified success, clean stop, tokens, tool calls, retries, non-progress events, wall time, and human rework.
5. Replace or append fixture rows with measured data.
6. Publish summary and raw CSV.

## Decision threshold

Promote the skill if it improves verified success or clean-stop behavior enough to justify overhead, and if it reduces fake success or repeated non-progress.
