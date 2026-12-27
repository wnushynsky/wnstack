---
name: sec-check
description: "Lightweight security check of your changes. A free regex pre-pass on the diff, then one fresh-context scout and one skeptic per candidate. Use after changing code that handles input, auth, SQL, shell, file paths, crypto, secrets, dependencies, CI or infra; before committing such changes; on a 'wnstack sec' hook note; or when asked to security-check or scan your changes."
argument-hint: "[worktree | staged | branch | commit <sha> | range <a..b> | since <rev>] [quick]"
---

# sec-check

A small security review for one change. It costs nothing when the change is not security-relevant, and two kinds of agent when it is. For a full audit of a whole repository, use the official `claude-security` plugin instead.

## 1. Pre-pass (free)

From the repository root, run:

    python3 -I ${CLAUDE_SKILL_DIR}/scripts/precheck.py diff <scope>

The scope is one of:

- `worktree` (the default): uncommitted and untracked changes
- `staged`
- `branch`: everything since the merge base with the default branch
- `commit <sha>`
- `range <a..b>`
- `since <rev>`: everything since a rev, committed or not, plus untracked files

The script prints the diff command, the changed files, the security surface those files touch, and regex hits on added lines.

## 2. Gate

- No changes: say so and stop.
- No hits and no surface: say "no security-relevant change", list the files, and stop. No agents.
- Only dependency manifests on the surface: review the added or bumped packages yourself, with no agents. Check that each is the real package, maintained, pinned, has no install scripts you did not expect, and has a name that is not a typosquat.
- Otherwise, continue.

## 3. Scout

Spawn one `wnstack:sec-scout` with `run_in_background: false`, and exactly this brief:

    Repository root: <absolute path>
    Diff command: <the diff command the pre-pass printed>
    Untracked files in scope: <absolute paths, or none>
    Pre-pass output:
    <the full pre-pass output>
    Checklist: <absolute path of ${CLAUDE_SKILL_DIR}/references/checklist.md>

Leave out the conversation and any claim that the code is safe. If the diff is over about 1,500 changed lines, split it by area, with one scout per area and at most three, all in the same message.

## 4. Skeptic

With `quick`, skip this step and mark every candidate rated MEDIUM or higher unconfirmed. Otherwise, spawn one `wnstack:sec-skeptic` for each candidate rated MEDIUM or higher, all in the same message. Give each the repository root, the diff command, and that one candidate verbatim.

- Drop candidates the skeptic rules FALSE, unless the only reason is a caller, source or hop nobody could confirm. Keep those, marked unconfirmed.
- Keep UNSURE candidates, marked unconfirmed.
- LOW-severity candidates get no skeptic, whatever their confidence. Report them as notes.

## 5. Report

    sec-check (<scope>): <n> confirmed, <m> unconfirmed, <k> notes

    1. HIGH — <title> (<CWE>) — <file:line>
       Exploit: <one sentence>
       Fix: <smallest fix>

For an unconfirmed finding or a note, write `/ confidence <C>` after the severity, and name any caller, source or hop the scout could not confirm.

If there are no findings and no notes, write one line saying what was checked: the files, the surface, and the agents that ran. Offer to fix confirmed findings. If a `quick` run has unconfirmed findings, offer a full `sec-check`. A fix follows the normal flow: the smallest change, a regression test if it is cheap, then `sec-check quick` on the fix.

Never paste a full secret value. A committed secret stays exposed even after it is removed, so tell the user to rotate it.

## Hooks

wnstack runs the pre-pass automatically, at no token cost:

- After every Edit or Write, it scans the new text. A hit comes back to you as a `wnstack sec:` note.
- After a `git commit` whose files touch the security surface, it asks you to run this skill on that commit.

Set `WNSTACK_SEC=off` to silence both, or `WNSTACK_SEC_COMMIT=off` for the commit note only. A line containing `wnstack:ignore` is skipped.
