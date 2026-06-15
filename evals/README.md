# Evaluations

This directory contains a small harness for loop-engineering measurement.

## Current fixture and measured run

`fixtures/tasks.yaml` is synthetic smoke data. It validates the reporting pipeline and metric definitions; it is not a claim that a model improved.

`results/2026-06-15-real-hermes.csv` is an initial measured Hermes CLI run across five local tasks. In that run, baseline and loop-skill modes both achieved 5/5 verified success, while loop-skill mode used more tokens/tool calls. That means the first benchmark supports a narrower recommendation: use this skill for high-ambiguity, multi-step, recurring, risky, or multi-agent work; avoid it for simple one-shot tasks.

## Real benchmark protocol

1. Choose fixed tasks.
2. Run baseline and loop-skill modes in fresh sessions.
3. Use the same model, toolsets, repo state, and time budget.
4. Record real outcomes: verified success, clean stop, tokens, tool calls, retries, non-progress events, wall time, and human rework.
5. Replace or append fixture rows with measured data.
6. Publish summary and raw CSV.

## Decision threshold

Promote the skill if it improves verified success or clean-stop behavior enough to justify overhead, and if it reduces fake success or repeated non-progress.
