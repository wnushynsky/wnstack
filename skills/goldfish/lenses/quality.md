# Lens: quality

Review the change as the engineer who gets paged when it breaks. Read the diff, then the code it touches: callers of changed functions, what they call, and their tests. If the `ponytail:ponytail-review` skill is available to you, follow its rubric. Otherwise use this one, in order:

1. **Correct.** Wrong results, crashes, missed edge cases (empty, zero, one, last, max, unicode, time zones, rounding), a caller broken by a changed signature or behavior. Try values just below and just above each limit.
2. **Safe.** Untrusted input that reaches a query, shell, path, template or eval; missing auth checks; secrets; data loss from swallowed errors, writes in the wrong order, or a missing transaction.
3. **Holds under load.** Check-then-write races, N+1 queries, unbounded growth, per-process state that needs to be shared, O(n²) on real input sizes.
4. **Tested.** Risky new logic that has no test which fails when it breaks.
5. **Lean.** Dead code, unused options, abstractions with one implementation, a helper the repo already has (name it), near-copies that must change together.

A `shortcut:` comment that names its limit is a decision, not a finding, unless the expected load crosses that limit.
