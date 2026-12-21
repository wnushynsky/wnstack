---
name: principle-spec-is-the-contract
description: "Apply to any work that runs from a spec. The builder is held to the spec and reviewers judge against it, so it must stay true; deviations are recorded, never silent."
disable-model-invocation: true
---

# The Spec Is the Contract

When work runs from a spec, the spec is what the builder is held to and what reviewers judge against. Keep it true.

- Number requirements and acceptance checks, so that code, tests and findings can cite them.
- The builder implements the plan and nothing more. Extra work needs a spec change first.
- If reality differs from the spec in a way that changes a requirement or an acceptance check, stop and ask. Otherwise record the deviation in the Decisions log and continue. Never deviate silently.
- A contested review finding goes into the Decisions log with its reason, so the next reviewer sees it.
- A newcomer must be able to build from the spec without the conversation. If it needs the chat, it is not finished.
