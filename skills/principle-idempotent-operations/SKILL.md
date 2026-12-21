---
name: principle-idempotent-operations
description: "Apply to commands, jobs, webhooks, migrations, setup steps and retry loops. Make each run converge to the same end state when repeated."
disable-model-invocation: true
---

# Idempotent Operations

Commands, jobs, webhooks, migrations and setup steps run more than once: after crashes, retries, double clicks and redelivered messages. Design each one so that a second run reaches the same end state as the first.

- Check and converge ("make sure X exists") instead of acting blindly ("create X").
- Use idempotency keys for external effects such as payments and emails.
- Write to a temporary location, then rename atomically.
- Make migrations safe to rerun, or record that they ran in the same transaction.
- Test it: run the operation twice and assert that the state matches a single run.
