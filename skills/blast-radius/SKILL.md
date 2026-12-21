---
name: blast-radius
description: "Before making a change, list what else it could break: callers, implementers, serialized data, config, users of public APIs, tests and docs. Use before changing a signature, return value, schema, config key, error type or shared behavior, or when asked 'what could this break'."
---

# Blast radius

For the symbol, file or behavior you are about to change, check:

1. **Direct callers.** Grep by name, including string and dynamic references: reflection, routes, dependency-injection keys, templates. Use the language server or type checker when there is one.
2. **Contracts.** Implementers of an interface, overrides, and serialized forms such as JSON fields, DB columns, cache keys, queue payloads and file formats. Include the readers of old data.
3. **Config and environment.** Keys read elsewhere, defaults, deploy manifests.
4. **Outside users.** Public APIs, CLI flags, exported packages, webhooks, other services.
5. **Tests and docs** that describe the old behavior.

Output a short list. Give each item its `path:line`, what breaks, and whether this change must touch it. Mark items you could not confirm. For a wide search, send an Explore agent and keep only the list.
