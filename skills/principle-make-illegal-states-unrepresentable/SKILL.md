---
name: principle-make-illegal-states-unrepresentable
description: "Apply when designing types or signatures in any typed language. Shape types so invalid combinations cannot be built."
disable-model-invocation: true
---

# Make Illegal States Unrepresentable

Design types so that invalid combinations cannot be built at all. If the type system rejects a value, nobody has to test for that bug.

- Replace boolean flags that must agree with one enum or sum type.
- Replace optional fields that are always set together with one nested type that is either present or absent.
- Wrap or brand primitives that mean different things: `UserId` and `OrderId`, cents and dollars.
- Build values through a parser or smart constructor that checks the invariants once.
- Avoid casts and `any`. Each one is an unchecked claim.
