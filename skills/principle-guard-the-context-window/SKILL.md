---
name: principle-guard-the-context-window
description: "Apply when context fills up: large outputs, long files, repeated reads, wide searches, fan-out. Send the bulk to subagents and keep conclusions in the main thread."
disable-model-invocation: true
---

# Guard the Context Window

In a long task, the main thread's context is the scarcest resource. Spend it on decisions, not on raw material.

- Send wide searches, big logs and many-file reads to a subagent, and keep only its conclusion.
- When you know where the part you need is, read only that part of the file.
- Pass subagents file paths, not pasted contents.
- Write long artifacts such as specs and reports to files, and link them instead of pasting them into chat.
