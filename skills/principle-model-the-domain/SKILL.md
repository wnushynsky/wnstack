---
name: principle-model-the-domain
description: "Apply to stateful logic, heavy branching, or one shape assumption repeated across files. Encode the domain in one structure, not in scattered conditionals."
disable-model-invocation: true
---

# Model the Domain

When the same branching on one shape appears in several places, or some combination of flags is nonsense, the domain is scattered across conditionals. Move it into one structure that the code consults:

- a state machine for lifecycles
- a table or registry for per-kind behavior
- a sum type for "exactly one of these"
- a reducer for state driven by events

Signs you need this: `if kind == ...` repeated across files, booleans that must agree with each other, comments that list the valid combinations, and bugs fixed in one branch but not in its siblings.
