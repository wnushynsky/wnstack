---
name: goldfish
description: "Fresh-eyes review by a subagent that has none of this conversation's context, of a spec, plan, design doc, diff, PR or any file. Use when the user says goldfish, fresh eyes or independent review, before relying on a plan, and whenever you would otherwise review your own work."
argument-hint: "<path | branch | PR | changes> [lens ...]"
---

# Goldfish review

A goldfish remembers nothing. It gets the artifact, the code the artifact touches, and one lens. That is what makes its review independent (principle-fresh-eyes).

## 1. Target

Work out what to review:

- A path: that file.
- `changes`, or nothing named: the uncommitted changes (`git diff HEAD` plus untracked files). If the tree is clean, the last commit.
- A branch: its diff against the merge base. A PR number: `gh pr diff <n>`.

Write down the exact command or paths the goldfish should use. It runs them itself.

## 2. Lenses

Lens files live in `${CLAUDE_SKILL_DIR}/lenses/`. The defaults:

| Target | Lenses |
| --- | --- |
| Spec, plan or design doc | `newcomer`, `design`, `readiness` |
| Code diff | `quality`, plus `conformance` when a spec covers the diff |
| Prose doc | `newcomer` |

If the user names lenses, use those. For a cheap pass, use one goldfish with the most relevant lens.

## 3. Brief

Spawn one `wnstack:goldfish` per lens, all in the same message, with `run_in_background: false`. The brief has exactly this shape:

    Review target: <absolute paths, or the exact git/gh command that prints the diff>
    Repository root: <absolute path>
    Lens: <absolute path to the lens file>
    Also read: <absolute paths to the spec or docs the lens needs, or "nothing">

Add nothing else: no conversation, no reasons for choices, no opinion of the work. Reasons the human already accepted belong in the artifact's Decisions log, where the goldfish will read them.

If no Agent tool is available, say that a review in the same context is a self-check, not a goldfish review, and stop.

## 4. Triage

You are the elephant now. Give each finding one verdict:

- **FIX**: real and worth fixing. Name the smallest fix.
- **CONTEST**: wrong or out of scope. Say why in one sentence, with evidence. In a spec loop, write it to the Decisions log.
- **ASK**: the human needs to decide.

Merge duplicates across lenses. Report the findings grouped by verdict, P0 first, numbered so the user can say "fix 2 and 4". Show each finding's confidence, and check a LOW-confidence finding against the code before you give it a verdict. Apply fixes only if the user asked, or if a spec loop owns them.
