---
name: principle-secure-by-default
description: "Apply to any code that touches input, identity, secrets, the network, dependencies, CI or model output. The secure path is the default path."
disable-model-invocation: true
---

# Secure by Default

Treat every input from outside the process as hostile. That includes requests, files, environment variables, queues, third-party responses and model output. The secure path is the default path, not an option the caller turns on.

- Parameterize queries and commands. Never build SQL, shell commands, HTML or file paths by joining strings with input.
- Check authorization in every handler that reads or changes data, for the specific object, not only "is logged in".
- Keep secrets in a secret store or the environment. Never put them in code, logs, URLs or error messages.
- Use the platform's crypto and its cryptographically secure random generator. Never roll your own. Never use MD5 or SHA-1 for anything security-related.
- Grant least privilege to tokens, IAM roles, database users, CI permissions and file modes.
- Pin dependencies. Adding one is a security decision: check its maintenance, its install scripts, and its name for typosquats.
- Treat model output that reaches a shell, a query, a file path or another tool as untrusted input.

The **sec-check** skill checks a diff against this list.
