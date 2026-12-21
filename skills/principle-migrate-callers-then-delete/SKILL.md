---
name: principle-migrate-callers-then-delete
description: "Apply when introducing an internal API that replaces an old one. Move every caller, then delete the old API in the same wave."
disable-model-invocation: true
---

# Migrate Callers, Then Delete

When a new internal API replaces an old one, move every caller and delete the old API in the same wave. Two ways to do one thing doubles the reading and the bugs, and "deprecated" internal code tends to live forever.

Find callers with grep and the type checker, including dynamic and string references. If the migration is too big for one change, split it into a stack, but the last change in the stack deletes the old path. The exception is a public API with outside users: version it and announce the removal.
