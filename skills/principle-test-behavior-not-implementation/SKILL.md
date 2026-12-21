---
name: principle-test-behavior-not-implementation
description: "Apply when writing, changing or keeping a test. Assert what the code's users can observe, so the test fails when behavior breaks and passes when only internals change."
disable-model-invocation: true
---

# Test Behavior, Not Implementation

A test checks what the code's users can observe: return values, output, stored state, emitted events, HTTP responses. It fails when that behavior breaks, and keeps passing when only the internals change.

- Mock only at true boundaries: the network, the clock, randomness, third-party services. Do not mock your own modules.
- One focused test that catches the bug beats padding for coverage.
- Name a test for the behavior it checks, such as "rejects expired tokens", not for the method it calls.
- If a test needs rewriting after every refactor, it is testing the implementation.
- Never weaken an assertion to make a change pass unless the intended behavior changed. If it did, say so.
