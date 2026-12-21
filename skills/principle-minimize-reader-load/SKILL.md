---
name: principle-minimize-reader-load
description: "Apply when code is hard to trace, or when shaping code for review. Count the layers, indirections and hidden state a reader must hold, and cut them."
disable-model-invocation: true
---

# Minimize Reader Load

Code is read far more often than it is written. Count what a reader must hold in their head to follow one path: layers, indirections, hidden state, flags, implicit ordering. Then reduce that count.

- Collapse wrappers and interfaces that have one caller or one implementation.
- Where the language allows it, prefer a flat sequence of steps over callbacks and inheritance.
- Keep mutable variables in the smallest scope. Return values instead of mutating arguments.
- Name things for what they mean in the domain, not for their type.
- Split a function by job, never by line count.
- Comment the why that the code cannot show. Delete comments that repeat the code.
