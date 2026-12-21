---
name: principle-attack-the-premise
description: "Apply when two or more fixes have failed on the same assumption, or when a request seems to fight the codebase. Write the premise down and test it directly."
disable-model-invocation: true
---

# Attack the Premise

When two fixes fail at the same point, they share an assumption. Stop fixing. Write the assumption down as one sentence, such as "the cache is cleared before the read". Then test it directly with a print, a debugger, a query or a minimal repro. Build the next fix only on a premise you have checked.

Requests get the same treatment. If what you were asked for seems to fight the codebase, write down the premise behind the request and check whether it holds before you build.
