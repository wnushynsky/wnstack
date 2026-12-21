---
name: principle-subtract-before-you-add
description: "Apply before an addition, refactor or rewrite. Remove dead weight first, then build on the smaller base."
disable-model-invocation: true
---

# Subtract Before You Add

Before you add to a design, remove what is dead: unused code, flags nobody sets, wrappers with one caller, compatibility shims whose callers are gone. Land the removal first, as its own step. The addition then lands on a smaller base, and the review sees two clear diffs.

A deletion needs the same proof as an addition. Grep for every reference, including strings, config and dynamic lookups, then run the tests.
