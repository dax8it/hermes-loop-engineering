---
name: loop-engineering
description: "Use when designing, operating, or reviewing bounded AI agent loops in Hermes: cron jobs, subagents, Kanban workers, repo automations, research loops, and public/private skill packaging for reusable loop doctrine."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [loop-engineering, agents, orchestration, cron, kanban, subagents, guardrails]
    related_skills: [subagent-driven-development, kanban-operations, ai-coding-agent-delegation]
---

# Loop Engineering

## Overview

Loop engineering treats the control loop as the unit of work, not the prompt. A good loop gives an agent a verifiable desired state, a way to observe current state, a bounded action space, a verifier, retry and stall rules, and a clear human handoff.

The core discipline: avoid open-ended “while true” autonomy. The loop should be engineered enough that a model can help with dynamic decisions while deterministic checks decide whether to continue, retry, escalate, or abort.

## When to Use

Use this skill when:

- Designing a recurring Hermes cron job that observes state and acts or reports.
- Turning a fuzzy request into a bounded agent workflow.
- Coordinating subagents, Kanban workers, or named Hermes profiles.
- Building repo automation around CI failures, issue triage, PR review, release checks, or monitoring.
- Running overnight or background experiments where success must be measured.
- Explaining or packaging loop-engineering as a reusable public skill.

Do not use this for:

- One-shot Q&A with no action loop.
- Simple commands where a single tool call answers the user.
- Fully deterministic scripts that do not need an LLM decision point.
- Unbounded “make it better” work without a success check.

## Core Loop Contract

Before starting any autonomous or semi-autonomous loop, define:

1. **Trigger** — what starts the loop: manual request, slash command, cron schedule, webhook, Kanban card, CI event.
2. **Goal** — the desired state in verifiable terms.
3. **Non-goals** — what the loop must not change.
4. **Observation** — exact state sources: files, APIs, tests, browser checks, CI status, database rows, logs.
5. **Action space** — allowed tools, allowed paths, allowed side effects, branch/worktree scope.
6. **Verifier** — deterministic command, test, browser smoke, API probe, or separate reviewer agent.
7. **Retry cap** — default two or three revision attempts before escalation.
8. **Stall detection** — repeated same tool output, no decreasing issue count, no file/state delta, repeated failed command.
9. **Human gate** — what decision requires the user.
10. **Audit trail** — where evidence is recorded outside active model context.
11. **Abort condition** — safety, budget, permissions, missing prerequisites, ambiguous requirements, or context pressure.

If the goal cannot be observed, the loop should not start. First reduce it into a LoopSpec or ask for the missing decision.

## Hermes Primitive Selection

### `delegate_task`

Use for short, bounded fork/join work where the parent needs an answer before continuing.

Good for focused research checks, implementation slices, spec review, code review, and independent diagnostics.

Limits: the parent blocks; the child is not durable; child summaries must be verified before reporting success; child agents cannot ask the user or preserve long-term workflow state.

### Kanban

Use for durable multi-agent loops.

Good for work that survives restarts, human unblock/review, multiple workers over task lifetime, worktrees and code pipelines, audit trails, and persistent named profile agents.

Rule: if the loop needs to be discoverable tomorrow, use Kanban instead of a bare `delegate_task` chain.

### Cron

Use for time/event recurrence.

Good for monitoring, daily briefs, status probes, periodic source verification, and script-only watchdogs.

Cron safety rules:

- Do not let cron recursively schedule more cron jobs.
- Prefer script-only mode when deterministic collection is enough.
- For LLM-backed cron, keep the prompt self-contained and attach only necessary skills.
- Always include a silence/no-change rule for monitors, so recurring jobs do not spam unchanged state.
- Use workdir only when project context is required.

### Skills

Use skills to encode class-level loop doctrine and reusable templates. Do not stuff a giant prompt into every cron job or subagent brief. Put stable procedures in `SKILL.md` and run-specific evidence in reports.

## Gate Taxonomy

Every checkpoint should be one of four gate types:

1. **Pre-flight gate** — blocks entry before side effects if prerequisites are missing.
2. **Revision gate** — sends work back to producer with specific feedback, bounded by retry cap.
3. **Escalation gate** — pauses for human decision when ambiguity or non-convergence remains.
4. **Abort gate** — stops to prevent damage, token burn, or unsafe action.

For every gate, specify trigger condition, failure behavior, and resumption point.

## Default Retry / Stall Policy

Recommended defaults:

- Max revision attempts: 3.
- Escalate if the same issue remains after 2 attempts.
- Escalate if issue count does not decrease between revisions.
- Abort or switch strategy after repeated identical tool failure/no-progress warnings.
- Do not retry external failures blindly; run one diagnostic, then choose a different path or report the blocker.

## Measurement Standard

Measure loops by **cost-adjusted verified success under bounded autonomy**.

Primary metrics:

- verified success rate;
- clean stop rate;
- fake or unverified success count;
- token estimate or actual token usage;
- tool call count;
- retry count;
- non-progress events;
- wall-clock time;
- human rework score.

A loop improves the system only when verified outcomes improve, unsafe/fake success drops, or wasted retries decrease enough to justify the overhead.

## Public vs Private Skill Packaging

Loop-engineering doctrine can be public when it is generic.

Safe in a public skill:

- LoopSpec template;
- gate taxonomy;
- retry and stall rules;
- Hermes primitive selection guidance;
- generic cron/subagent/Kanban patterns;
- verification checklist;
- examples with fake paths and fake repo names.

Keep private/local:

- user names and private profile names;
- local filesystem paths;
- credentials, tokens, provider/account config;
- client/project memory;
- private cron job prompts;
- actual delivery channels;
- private ledger contents or incident details.

Best pattern: ship a public class-level skill plus private local overlays for environment-specific wiring.

## Procedure

1. Draft LoopSpec using `templates/loop-spec.yaml`.
2. Classify primitive: `delegate_task`, Kanban, cron, script-only cron, or manual loop.
3. Define gates and retry/stall policy before execution.
4. Set isolation: workdir, branch, worktree, allowed paths, allowed side effects.
5. Run pre-flight checks.
6. Execute one loop iteration at a time.
7. Verify using deterministic evidence or a separate reviewer.
8. If verification fails, run a bounded revision cycle.
9. Escalate or abort on non-convergence.
10. Write a run report using `templates/loop-run-report.md`.
11. Promote durable learnings into the relevant class-level skill or reference file.

## Common Pitfalls

1. Fuzzy goals cause infinite drift. Convert “make it better” into a measurable success check before starting.
2. Self-review is not enough. Use deterministic tests or a separate reviewer agent for non-trivial work.
3. More iterations are not architecture. If the loop is repeating the same action, change strategy or escalate.
4. Cron needs silence rules. A recurring monitor without no-change suppression becomes noise.
5. Memory is not a task board. Use Kanban or repo artifacts for active workflow state; memory is for durable facts and reusable learning.
6. Public skills must be scrubbed. Generic doctrine is shareable; private paths, agents, credentials, and project memory are not.
7. Do not add a new core tool just because the pattern is useful. Prefer skill plus CLI/script plus existing tools unless structured core tool I/O is truly necessary.

## Verification Checklist

- [ ] LoopSpec exists and names trigger, goal, observation, action space, verifier, retry cap, and human gate.
- [ ] Success is externally observable.
- [ ] Side effects are scoped and approved.
- [ ] Work is isolated when editing code.
- [ ] Revision loop has a hard cap.
- [ ] Stall/no-progress behavior is defined.
- [ ] Final result is backed by real tool output, tests, or artifacts.
- [ ] Run report captures evidence paths, commands, decisions, and next action.
- [ ] Public materials are scrubbed of private paths, credentials, client/project memory, and local-only profile details.

## References

- `templates/loop-spec.yaml` — starter contract for a bounded agent loop.
- `templates/loop-run-report.md` — final report shape for loop evidence and handoff.
- `references/hermes-loop-patterns.md` — Hermes primitive map and examples.
- `references/public-loop-skill-packaging.md` — guidance for publishing the generic skill while keeping private overlays local.
