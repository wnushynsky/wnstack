---
name: principle-prove-it-works
description: "Apply after a task, before declaring it done. Verify against the real artifact (run it, read the actual value, inspect the diff), not a proxy or 'it compiles'."
disable-model-invocation: true
---

# Prove It Works

Done means you checked the real thing: ran the feature, read the actual output, called the endpoint, opened the page, inspected the diff. "It compiles", passing tests that don't cover the change, a subagent's own report and a file's timestamp are all proxies.

Script the check when you can, so a reviewer can rerun it, and show its output in your report. If you could not run something, say what and why. Never describe output you did not see.
