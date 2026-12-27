---
name: spec
description: "Spec-driven development, a small take on the Elephant-Goldfish Model. The elephant (you, with the context) drafts a spec and builds to it. Goldfish subagents with no conversation context review the spec before the build and the diff after it. Specs live in the repo, so any agent can pick one up. Use for /spec, 'write a spec', 'spec this', medium or large changes, or work to hand off to another agent."
argument-hint: "new <task> | review [quick] | exec [handoff] | check | status | handoff | drift  [spec path]"
---

# spec

The elephant knows the background and writes it down. The goldfish knows nothing, and finds what is missing. The spec is the handover between them, and between you and any other agent (principle-spec-is-the-contract, principle-fresh-eyes).

## Files

Each spec is a folder. If the repo already has a `docs/` directory, it goes in `docs/specs/<id>/`; otherwise in `specs/<id>/`. `<id>` is a short kebab-case slug.

- `SPEC.md` is the contract. Its template is at `${CLAUDE_SKILL_DIR}/references/template.md`.
- `review-<n>.md` holds goldfish spec-review round n and your triage.
- `check-<n>.md` holds goldfish diff-review round n and your triage.

State lives in the `status:` field of SPEC.md's front matter, so any session or agent can resume. The states are `draft`, `reviewed`, `building`, `built` and `verified`.

## Commands

To find the spec, use the path given. Otherwise use the only spec whose status is not `verified`. Otherwise ask which one. Then run exactly one command and stop at its gate.

| Command | Valid in state | Gate offers |
| --- | --- | --- |
| `new <task>` | any | `review`, `review quick`, `exec` |
| `review [quick]` | draft, reviewed | `exec` |
| `exec [handoff]` | reviewed, building (resumes), or draft if the user chooses it at the gate | `check` |
| `check` | built | commit, or another `check` |
| `status` | any | the next valid command |
| `handoff` | draft, reviewed | `check` after the outside agent finishes |
| `drift` | verified | none |

For an out-of-order command, say what state the spec is in and which commands are valid, then stop.

## new: draft the spec (elephant)

1. **Ground it.** Read the code the task touches: entry points, callers, tests, and the nearest README. Name what exists before proposing anything new.
2. **Challenge it.** Restate the goal and the smallest change that meets it. If the premise looks wrong, say so now (principle-attack-the-premise).
3. **Ask at most three questions**, and only ones whose answers change the design. Everything else becomes a written assumption.
4. **Write `SPEC.md`** from the template:
   - It must stand alone. A newcomer builds it without this conversation. Link files by path, and give each fact its source.
   - Requirements `R1..` are testable. Each acceptance check `A1..` names the requirement it covers and the command or observation that proves it.
   - Plan units `U1..` are small and ordered. Each lists its files and ends in a check.
   - Tag unknowns about outside systems `[UNVERIFIED]`, with how to verify them, or `[ACK]` when the human accepts the risk.
   - The design names the data shapes first. Each rejected alternative gets one line.
5. **Gate.** Recommend a goldfish review if any of these hold: two or more production files, a public API, async or concurrent code, a trust boundary, a migration, or any `[UNVERIFIED]` tag. Otherwise say that going straight to exec is reasonable. Offer `review`, `review quick` and `exec`. Stop.

## review: goldfish the spec

1. **Lenses.** Use `newcomer`, `design` and `readiness` from `${CLAUDE_SKILL_DIR}/../goldfish/lenses/`. With `quick`, use one goldfish with the `readiness` lens.
2. **Spawn** one `wnstack:goldfish` per lens, all in one message. The brief, verbatim shape:

       Review target: <absolute path to SPEC.md>
       Repository root: <absolute path>
       Lens: <absolute path to the lens file>
       Also read: nothing

   Add nothing else. The reasons the human accepted are already in the Decisions log.
3. **Triage** each finding with one verdict, after checking a LOW-confidence finding against the code:
   - FIX: edit the spec.
   - CONTEST: append `D<n> (contested, review-<r> #<k>): <reason>` to the Decisions log.
   - ASK: add it to Open questions and ask the human.

   Write `review-<n>.md` with the raw findings first, then your verdict on each.
4. **Loop.** After the FIX edits, run a new round with new goldfish. Never reuse a goldfish. Stop when a round has no P0 or P1 marked FIX or ASK, or after three rounds. At three, show what is left and ask.
5. **Gate.** Set `status: reviewed`. Show the review file paths, a summary of the changes, and any open questions. Wait for the human to say `exec`. Stop.

## exec: build to spec (elephant)

1. **Baseline.** Before the first edit, record `baseline:` in the front matter: the output of `git stash create` if tracked files have uncommitted changes (a commit of that state; the working tree is untouched), otherwise `git rev-parse HEAD`. List untracked files that already exist under `baseline_untracked:`. Set `status: building`. When resuming from `building`, keep both fields and skip to step 2.
2. **Build** the unchecked plan units in order. After each unit, run its check, then tick its box. Follow the rules in the `engineer` skill: ponytail style, tdd for bugs, small steps.
3. **Scope** is the plan. No extra features, refactors or cleanups unless a unit names them.
4. **Deviations.** If reality breaks a requirement or an acceptance check, stop and ask. Otherwise append `D<n> (deviation): <what, why>` and carry on. Never deviate silently.
5. **Acceptance.** Run every acceptance check. Under each one in the spec, record `Result: pass|fail (<command>)`.
6. **Gate.** Set `status: built`. Offer `check`. Stop.

With `exec handoff`, elephant subagents do the building. Group the units into independent slices that share no files. Spawn one `wnstack:elephant` per slice, all in one message. Give each the goal, the absolute path to `engineer/SKILL.md`, the spec path and its unit ids. Add `isolation: "worktree"` when slices run in parallel. Elephants never edit SPEC.md: you alone tick the units they report as passed and append their deviations as `D<n>`. Merge their results, rerun every acceptance check yourself, then continue at step 6.

## check: goldfish the diff

1. **Input.** Collect `git diff <baseline>`, plus untracked files not listed in `baseline_untracked`. Because the baseline includes any uncommitted work from before exec, only the build's changes show. List the `baseline_untracked` files as not reviewed in the report. If any input cannot be read, report incomplete coverage and stop.
2. **Spawn** goldfish in one message: `conformance` (with `Also read:` set to the SPEC.md path) and `quality`. Run the sec-check pre-pass with scope `since <baseline>`, and drop its entries for `baseline_untracked` paths. If what is left shows hits or code on the security surface, run **sec-check** in parallel.
3. **Triage** as in review. You build the FIX items, then run their checks. Write `check-<n>.md`.
4. **Loop** with new goldfish until a round has no P0 or P1 marked FIX or ASK, for at most two rounds. Then ask.
5. **Done.** When every acceptance check passes and no P0 or P1 remains, set `status: verified`. Report what was built, the evidence, any contested findings, and what was not checked. Offer to commit.

## status

Read the front matter and the plan. Report the state, units done out of the total, open questions, and the next valid command.

## handoff

Print a prompt the user can give to any agent, such as another Claude session, Codex or Cursor:

    Read <absolute spec path> in full, including the Decisions log.
    Build the unchecked units in the Plan, in order. Run each unit's check before ticking it.
    Change nothing outside the plan. If the code contradicts a requirement, stop and report.
    Record any other deviation in the Decisions log. Then run every acceptance check and record the results.
    Do not commit.

Set `baseline:` first, as exec step 1 does. When the outside agent is done, set `status: built` and run `check` here.

## drift

For each spec with `status: verified`, or for the one named, spawn one `wnstack:goldfish` with the `conformance` lens. Its target is the files the spec names in the current code, not a diff. Report only the differences: the requirement, the code evidence, and a proposal. The proposal is one of: change the code, update the spec, or record an accepted deviation. Edit nothing.

## Rules

- Never claim a goldfish review when no subagent ran. Without the Agent tool, say so and offer exec.
- Write reports to files and link them. Chat gets the summary.
- The human approves exec and decides ASK items. Familiarity never skips a gate.
