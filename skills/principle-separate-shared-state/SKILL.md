---
name: principle-separate-shared-state
description: "Apply when concurrent actors (threads, processes, jobs, agents, users) might write the same file, row, key or branch. Remove the sharing before adding locks."
disable-model-invocation: true
---

# Separate Shared State

When concurrent actors can write the same file, row, key or branch, remove the sharing before you reach for locks.

- Give each actor its own slice: per-worker files, per-tenant keys, a worktree and branch per agent.
- Merge results in one place, under one owner.
- If the sharing must stay, use the store's atomic primitive: a transaction, a compare-and-swap, a unique constraint. Do not check and then write.
- Check-then-write in application code is a race condition. Look for it in review.
