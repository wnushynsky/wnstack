---
name: principle-guard-the-boundaries
description: "Apply when wiring validation, error handling or adapters. Parse and check input at system boundaries, trust internal types, and keep business logic pure."
disable-model-invocation: true
---

# Guard the Boundaries

Untrusted or untyped data enters through a few places: HTTP handlers, CLI arguments, files, environment variables, queues, third-party APIs and model output. Parse and validate it there, once, into types the rest of the code can trust. Inside the boundary, do not check again what the type already guarantees.

- Parse, don't only validate: turn the raw value into a typed value, or reject it.
- Reject bad input at the boundary with a clear error. Do not carry half-valid data inward.
- Keep business logic free of framework and transport types. Adapters translate at the edge.
- Error handling at the boundary is policy: retry, map to a status code, log. Inside, let errors propagate.
