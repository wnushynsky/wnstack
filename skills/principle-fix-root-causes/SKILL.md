---
name: principle-fix-root-causes
description: "Apply when debugging. Trace each symptom back to the first place the system went wrong, and fix it there."
disable-model-invocation: true
---

# Fix Root Causes

Trace each symptom back to the first place the system went wrong, and fix it there. A guard further down, such as "if x is null, skip", is a fix only when the state it handles is legitimate. Otherwise it hides the bug, and the next caller runs into it.

Keep asking why this value got here, until the answer is a decision in the code rather than a consequence of one. Fix that decision once, in the shared code. Then grep for sibling code with the same flaw.
