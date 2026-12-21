---
name: principle-fail-loudly
description: "Apply when writing error handling. Never swallow an error. Errors say what failed, with what input, and what to do next."
disable-model-invocation: true
---

# Fail Loudly

An error you swallow turns into a wrong result somewhere else, later, with no trace back to the cause.

- Never catch an error and ignore it. Catch only where you can do something: retry, fall back on purpose, or add context and rethrow.
- An error message says what failed, with which input, and what to do next.
- Do not return null, an empty value or a default to hide a failure the caller needs to know about.
- Assert assumptions where a broken assumption means a bug.
- Failure logs carry the identifiers needed to track the failure down. They never carry secrets or personal data.
