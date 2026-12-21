---
name: principle-data-shape-first
description: "Apply before writing logic. Settle the types, data structures, ownership and mutation before the code that uses them."
disable-model-invocation: true
---

# Data Shape First

Before you write logic, write down the data: the types, what owns each value, what is stored and what is derived, and who changes it. Most logic follows from the right shape. Most bugs come from a wrong one.

- Name each core type and its invariants in one or two sentences.
- Store each fact once. Derive the rest.
- Decide what is immutable. Limit who can write.
- If two concurrent actors touch the same data, decide its owner now.

Build the scaffold first: types, interfaces, and the empty flow. Then add features. A feature built on the wrong shape is rework.
