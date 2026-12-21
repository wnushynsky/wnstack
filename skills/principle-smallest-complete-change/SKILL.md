---
name: principle-smallest-complete-change
description: "Apply to any code change. Write the least new code that fully solves the task: skip what nobody asked for, reuse what exists, prefer the standard library, then write the minimum. Be lazy about the solution, never about completeness."
disable-model-invocation: true
---

# Smallest Complete Change

Take the first option that fully works:

1. It does not need to exist. Name what you skipped in one line.
2. The codebase already has it. Use it the way the code around it does.
3. The standard library or the platform has it.
4. An installed dependency has it. Never add a dependency for a few lines.
5. Otherwise, write the minimum code that works.

Complete means the change reaches every place it must: callers, tests, fixtures, config, exports, and docs that describe the old behavior. Find them all before you edit.

Add no abstraction, option, wrapper or "for later" code until a second real caller needs it. A known shortcut gets one comment: `shortcut: <limit>, <when to upgrade>`.

Never cut validation at trust boundaries, error handling that prevents data loss, security, or accessibility.

The `ponytail` plugin enforces this style, with levels. When it is installed, follow it.
