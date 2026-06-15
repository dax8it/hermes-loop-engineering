# Hermes Loop Engineering

A public skill pack and evaluation harness for designing **bounded AI agent loops** in Hermes-Agent.

Loop engineering is not infinite autonomy. It is bounded agent operation:

> explicit goal → observable state → allowed actions → verification → retry cap → human escalation

This repository is intentionally generic. It does not include private profile configuration, credentials, local paths, client memory, or user-specific cron jobs.

## What is included

```text
skills/autonomous-ai-agents/loop-engineering/
  SKILL.md
  templates/loop-spec.yaml
  templates/loop-run-report.md
  references/hermes-loop-patterns.md
  references/public-loop-skill-packaging.md
examples/
  manual-loop/
  cron-watchdog/
  delegate-review-loop/
  kanban-worktree-loop/
evals/
  harness/run_eval.py
  fixtures/tasks.yaml
  results/
media/
  loop-engineering-explainer.mp4
```

## What this is for

Use the skill when an agent workflow needs:

- a verifiable goal instead of a fuzzy prompt;
- bounded retries instead of open-ended iteration;
- deterministic verification or separate review;
- clear escalation to a human;
- an audit trail of what was attempted and why it stopped.

## What this is not for

Do not add loop ceremony to simple one-shot tasks:

- arithmetic;
- a single file read;
- a deterministic shell command;
- a quick factual lookup;
- any task where a normal tool call is already enough.

Good loop engineering includes knowing when **not** to loop.

## Install locally

Copy the skill directory into a Hermes skill root or add the repository as an external skill directory, depending on your Hermes setup.

Direct copy example:

```bash
mkdir -p ~/.hermes/skills/autonomous-ai-agents
cp -R skills/autonomous-ai-agents/loop-engineering ~/.hermes/skills/autonomous-ai-agents/
```

Then start a fresh Hermes session and ask for the `loop-engineering` skill.

## Run checks

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -U pip pytest pyyaml
pytest -q
python evals/harness/run_eval.py --tasks evals/fixtures/tasks.yaml --out evals/results/latest_smoke.csv --summary evals/results/latest_summary.md
```

## Measurement standard

The key metric is **cost-adjusted verified success under bounded autonomy**.

Track at minimum:

- verified success rate;
- clean stop rate;
- fake/unverified success count;
- token estimate or actual tokens;
- tool calls;
- retry count;
- non-progress events;
- wall-clock time;
- human rework score.

A loop is useful only if it improves verified outcomes or reduces unsafe/wasteful behavior enough to justify its overhead.

## Current result status

Two result types are included:

- `evals/results/2026-06-15-smoke.csv` — synthetic smoke fixture that validates the scoring pipeline. It is not a model-performance claim.
- `evals/results/2026-06-15-real-hermes.csv` — initial real Hermes CLI benchmark across five local tasks, comparing baseline prompts against the same tasks with the loop-engineering skill loaded.
- `evals/results/2026-06-15-stress-hermes.csv` — requested stress benchmark covering ambiguous refactor drift, producer/reviewer work, repeated watchdog behavior, intentional verifier failure/retry cap, and public-side-effect escalation.

The first simple-task run showed that the loop skill improved neither success nor efficiency where baseline already achieved 5/5 verified success. The stress run also achieved 5/5 verified success in both modes, while loop-skill mode used more tokens/tool calls overall; the one clear scenario-level improvement was the repeated no-change watchdog. Current interpretation: this skill should not be auto-applied to ordinary one-shot tasks. It is best reserved for workflows where the contract itself matters: durable recurrence, risky side effects, non-progress detection, reviewer separation, or explicit fail-closed escalation.

See `evals/results/` for CSV and summary files.

## Public/private boundary

Safe to publish:

- generic LoopSpec templates;
- gate taxonomy;
- retry and stall rules;
- Hermes primitive selection guidance;
- scrubbed examples;
- benchmark methodology.

Keep local/private:

- credentials;
- local filesystem paths;
- private profile names;
- actual cron delivery channels;
- client/project memory;
- private ledger contents.

## License

MIT.
