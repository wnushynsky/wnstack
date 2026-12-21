---
name: debug
description: "Root-cause debugging: reproduce, narrow down, test hypotheses, and fix where the system first goes wrong. Use for a bug, a failing or flaky test, a crash, wrong output, or a question like 'why does X happen'."
---

# Debug

1. **Reproduce.** Get one command that shows the failure. If you can't reproduce it, collect logs, inputs, versions and timing first. If it is flaky, run it in a loop until you know how often it fails.
2. **Narrow.** Shrink the input and the code path. If it used to work, bisect with `git bisect`. Remove parts until the failure goes away. The last part you removed is a lead.
3. **Hypothesize, then test.** Write one sentence: "X happens because Y". Design a check that would prove it wrong, such as a print, a breakpoint, an assertion or a query, and run it. If two fixes fail on the same assumption, apply **principle-attack-the-premise**.
4. **Find the first wrong state.** Walk back from the symptom to the point where a value first went wrong. That is where the fix goes, not where the crash happened (**principle-fix-root-causes**).
5. **Fix it and lock it in.** If there is a cheap test target, use **tdd**. Grep for sibling code with the same flaw.
6. **Clean up.** Remove debug prints and temporary asserts.

Report the root cause in one sentence, the evidence, the fix, and the check that now passes. Mark anything you inferred but did not observe.
