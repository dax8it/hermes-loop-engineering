# Hermes loop patterns

## Pattern 1: Manual LoopSpec before action

Use when the user gives a fuzzy goal.

1. Convert the goal into a LoopSpec.
2. Identify the success check.
3. Ask only if the missing decision changes the action path.
4. Execute one bounded iteration.
5. Verify and report.

## Pattern 2: Script-only cron watchdog

Use when collection and thresholding are deterministic.

- Trigger: cron schedule.
- Observe: script probes system/API state.
- Act: script prints only when there is something worth reporting.
- Verify: script exit code and stdout.
- Human gate: only for remediation, not for observation.

## Pattern 3: LLM-backed cron brief

Use when a model must summarize changing context.

- Attach only the necessary skills.
- Keep prompt self-contained.
- Include no-change silence rules.
- Include explicit source and citation requirements.
- Avoid recursive scheduling.

## Pattern 4: `delegate_task` reviewer loop

Use when the parent agent needs a short answer or review before continuing.

- Producer subagent implements or investigates.
- Reviewer subagent evaluates against a rubric.
- Parent verifies artifacts before reporting success.
- Retry cap is two or three attempts.

## Pattern 5: Kanban worktree loop

Use for durable code work.

- Orchestrator writes small cards with acceptance criteria.
- Worker uses an isolated worktree.
- Reviewer verifies with real commands.
- Board comments hold the handoff trail.
- Human unblocks ambiguous decisions.

## Pattern 6: Fail-closed research loop

Use for source-gathering tasks where fabricated citations are unacceptable.

- Fetch sources first.
- Remove unciteable claims.
- Record failed fetches as failures, not evidence.
- Stop rather than synthesize from missing sources.
