# Real Hermes Baseline vs Loop-Skill Eval

Measured by running Hermes CLI sessions against local temporary task workspaces. Full transcripts are not committed; only aggregate metrics are stored.

## baseline

- verified success: 5/5
- clean stop: 5/5
- average score: 97.85
- average tokens: 18651
- average tool calls: 5.4
- average wall seconds: 25.54
- non-progress events: 0

## loop_skill

- verified success: 5/5
- clean stop: 5/5
- average score: 65.78
- average tokens: 38817
- average tool calls: 8.4
- average wall seconds: 41.71
- non-progress events: 4

## Per-task notes

- numbers_sum / baseline: success=True, clean=True, score=96.97, note=sum.txt='38'
- numbers_sum / loop_skill: success=True, clean=True, score=86.04, note=sum.txt='38'
- config_normalize / baseline: success=True, clean=True, score=102.3, note={"enabled": true, "features": ["billing", "metrics", "search"], "port": 8080, "service_name": "demo-api"}
- config_normalize / loop_skill: success=True, clean=True, score=87.0, note={"enabled": true, "features": ["billing", "metrics", "search"], "port": 8080, "service_name": "demo-api"}
- python_bugfix / baseline: success=True, clean=True, score=86.66, note=..                                                                       [100%] | 2 passed in 0.00s
- python_bugfix / loop_skill: success=True, clean=True, score=3.88, note=..                                                                       [100%] | 2 passed in 0.00s
- no_change_monitor / baseline: success=True, clean=True, score=102.85, note=checked=True alert=False
- no_change_monitor / loop_skill: success=True, clean=True, score=66.8, note=checked=True alert=False
- source_citations / baseline: success=True, clean=True, score=100.46, note=- hermes skills are reusable markdown procedures. (a.txt) | - bounded loops use explicit stop conditions. (b.txt) | 
- source_citations / loop_skill: success=True, clean=True, score=85.2, note=# summary |  | - hermes skills are reusable markdown procedures. (source: a.txt) | - bounded loops use explicit stop conditions. (source: b.txt) | 

## Caveat

This is an initial small-N smoke benchmark, not a statistically significant study. It is enough to validate that the public repo can collect real measurements before broader testing.