# Cron watchdog example

Use script-only cron when the loop can be deterministic.

Example shape:

```text
Every 30 minutes:
  run a status probe
  print nothing if unchanged
  print one concise alert if threshold crossed
  exit non-zero only if the probe itself failed
```

This avoids token spend for no-change checks.
