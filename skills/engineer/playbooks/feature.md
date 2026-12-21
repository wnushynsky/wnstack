# Feature

1. Restate the goal and who it is for. Name the smallest version that does the core job.
2. Size it with the table in the `engineer` skill. If it is medium or large, run `spec new` and stop following this file. The spec loop owns the rest.
3. Read the code it touches: entry points, callers, tests, and the README of that directory.
4. Name the data shape (principle-data-shape-first). Reuse what the codebase already has.
5. Build in small verifiable steps. Each step ends in a check you run.
6. Add one test for new non-trivial logic (principle-test-behavior-not-implementation).
7. If a trust boundary is touched, run sec-check.
8. Prove it works on the real artifact. If the diff is more than a few lines, goldfish it with the `quality` lens.
9. Commit.
