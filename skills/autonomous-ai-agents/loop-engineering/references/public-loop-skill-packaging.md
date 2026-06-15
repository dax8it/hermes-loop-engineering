# Public loop-engineering skill packaging

A loop-engineering skill can be public if it teaches reusable control-loop doctrine rather than one user's private setup.

## Public-safe content

- LoopSpec template.
- Gate taxonomy: pre-flight, revision, escalation, abort.
- Retry caps and stall detection rules.
- Hermes primitive selection: `delegate_task` vs Kanban vs cron vs script-only cron.
- Verification/reporting checklist.
- Generic examples with fake paths, fake projects, and fake profile names.
- Guidance to prefer skills, CLI commands, scripts, or plugins over new core tools unless the capability truly requires structured core tool I/O.

## Keep private or local

- Real user names, profile names, and internal worker names unless intentionally public.
- Local filesystem paths.
- Credentials, tokens, provider/account setup.
- Client/project memory, strategy, or unpublished operations.
- Actual cron prompts and delivery channels.
- Private ledger contents, checkpoint filenames, or incident details.

## Recommended public package shape

```text
skills/autonomous-ai-agents/loop-engineering/SKILL.md
skills/autonomous-ai-agents/loop-engineering/templates/loop-spec.yaml
skills/autonomous-ai-agents/loop-engineering/templates/loop-run-report.md
skills/autonomous-ai-agents/loop-engineering/references/hermes-loop-patterns.md
```

## Publication checklist

- [ ] Skill name is class-level, not session/task-specific.
- [ ] Description starts with “Use when ...”.
- [ ] Examples are generic and scrubbed.
- [ ] Supporting templates are reusable.
- [ ] Private overlays are documented as local-only, not included.
- [ ] No secrets, local absolute paths, private cron details, or client memory.
