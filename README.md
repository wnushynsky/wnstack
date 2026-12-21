# wnstack

An opinionated engineering stack for Claude Code, inspired by poteto's [pstack](https://github.com/cursor/plugins/tree/main/pstack). It has three parts:

1. **Engineering practices as skills.** 23 short principle skills and a few workflow skills, routed by one entry skill, `/wnstack:engineer`.
2. **Spec-driven development.** A slimmed take on Google's [Elephant-Goldfish Model](https://egm.dev). An **elephant** (with the context) writes a spec and builds to it. **Goldfish** subagents (with no conversation context) review the spec before the build and the diff after it.
3. **A lightweight security check on every change.** A free regex pre-pass runs on every edit. On risky diffs, one scout agent hunts and one skeptic agent tries to disprove each finding. It takes the shape of Anthropic's `claude-security` plugin, scaled down to a single diff.

It pairs with [ponytail](https://github.com/DietrichGebert/ponytail), which the `engineer` skill uses as its default coding style when it is installed. Install ponytail separately, from its own marketplace.

## Install

In a Claude Code session:

```
/plugin marketplace add wnushynsky/wnstack
/plugin install wnstack@wnstack
```

From a shell, use `claude plugin marketplace add wnushynsky/wnstack` and `claude plugin install wnstack@wnstack`.

Updates arrive with each [release](https://github.com/wnushynsky/wnstack/releases). Auto-update is off by default for third-party marketplaces. Turn it on for wnstack under **Marketplaces** in `/plugin`, or run `/plugin marketplace update wnstack` to update by hand. To pin a release, add the marketplace with its tag: `wnushynsky/wnstack#v<version>`.

## Skills

| Skill | What it does |
| --- | --- |
| `engineer` | The entry point. Sizes the task, routes it, and holds the non-negotiables, the principles index and the playbooks. |
| `spec` | Spec-driven development: `new`, `review [quick]`, `exec [handoff]`, `check`, `status`, `handoff`, `drift`. |
| `goldfish` | Fresh-eyes review of any file, diff, PR or spec, through lenses: `newcomer`, `design`, `readiness`, `conformance`, `quality`. |
| `sec-check` | Security check of a diff: a free pre-pass, then a scout and skeptics only if needed. |
| `tdd`, `debug`, `blast-radius`, `commit` | Workflow skills. |
| `principle-*` | 23 principles in five groups: core, architecture, verification, security and process. They are loaded on demand by `engineer`, or invoked directly. |

Agents: `elephant` (builder), `goldfish` (fresh-context reviewer), `sec-scout` and `sec-skeptic`.

Commands are namespaced: `/wnstack:engineer`, `/wnstack:spec`, and so on. To start every session in engineer mode, add `"env": { "WNSTACK_AUTO": "1" }` to `~/.claude/settings.json`.

## The spec loop

```
spec new <task>   elephant grounds itself in the code and writes specs/<id>/SPEC.md
spec review       3 goldfish (newcomer, design, readiness) → triage: FIX / CONTEST / ASK
                  loops with new goldfish until no P0/P1 remain (max 3 rounds)
spec exec         elephant builds the plan units in order, each ending in a check
                  (exec handoff: one elephant subagent per independent slice, in worktrees)
spec check        goldfish (conformance + quality) on the diff since the baseline, plus sec-check if risky
```

Each step stops at a gate for you. State lives in the spec's front matter, so any session can resume, and `spec handoff` prints a prompt that lets Codex, Cursor or another Claude session build from the same file. Contested findings go into the spec's Decisions log, so the next goldfish does not raise them again.

## Security hooks

| When | Cost | What happens |
| --- | --- | --- |
| Every Edit or Write | Free (regex) | Secrets, injection sinks, TLS-off, weak crypto, CORS `*`, CI script injection and similar. Hits come back to Claude as a `wnstack sec:` note. |
| After `git commit` | Free (regex) | If the commit touches the security surface (auth, sessions, SQL, uploads, dependencies, CI, infra and so on), Claude is asked to run `sec-check` on it. |
| `sec-check` | 0 to 2 kinds of agent | Gate first. No agents if nothing is security-relevant. |

Settings: `WNSTACK_SEC=off` silences both hooks, and `WNSTACK_SEC_COMMIT=off` silences only the commit nudge. A line containing `wnstack:ignore` is skipped. The commit nudge works with command-rewriting hooks such as rtk. For full-repository audits, use the official `claude-security` plugin.

## Development

```
python3 -I tests/test_precheck.py
python3 -I skills/sec-check/scripts/precheck.py diff [worktree|staged|branch|commit <sha>|range <a..b>|since <rev>]
claude plugin validate .
```

Releases: don't bump `.claude-plugin/plugin.json` by hand. release-please keeps an open release PR that sets the version from the Conventional Commit types (`fix` gives a patch, `feat` a minor, `!` a major; below 1.0, `!` gives a minor) and updates `CHANGELOG.md`. Merge it to tag and publish the release.

See [NOTICE.md](NOTICE.md) for credits.
