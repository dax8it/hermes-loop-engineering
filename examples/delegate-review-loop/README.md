# Delegate review loop example

Use a producer/reviewer split:

1. Parent defines acceptance criteria.
2. Producer subagent performs a bounded implementation or research pass.
3. Reviewer subagent checks the result against a rubric.
4. Parent verifies artifacts with real commands before reporting success.
5. Retry at most two or three times before escalation.
