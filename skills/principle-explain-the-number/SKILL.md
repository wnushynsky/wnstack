---
name: principle-explain-the-number
description: "Apply before trusting, reporting or acting on a measured number (speedup, latency, throughput, error rate, eval score). Find what limits it and rule out measuring the wrong thing."
disable-model-invocation: true
---

# Explain the Number

Before you report or act on a measured number, explain it. What limits it? Does it measure the work you think it does, or a warm cache, a different input size, a debug build, or noise?

- Run it more than once. Report the spread, not only the best run.
- Compare under the same conditions, changing one variable at a time.
- Distrust a number that has no plausible mechanism behind it, especially a large win.
- Report the units, input size, machine and build mode along with the number.
