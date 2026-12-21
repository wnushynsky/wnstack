---
name: principle-small-verifiable-steps
description: "Apply to multi-step work (sweeps, migrations, runs of similar edits) and to ordering commits and PRs. Each unit ends in a check you run before starting the next."
disable-model-invocation: true
---

# Small Verifiable Steps

Break multi-step work into units that each end in a check you can run: a test, a build, or a command with an expected output. Verify each unit before you start the next, so that a failure points at one small change.

Order the units so the sequence proves itself: scaffold and types first, then behavior, then callers, then deletion of the old path. Make one logical change per commit. A PR stack follows the same order, and every PR in it builds and passes on its own.
