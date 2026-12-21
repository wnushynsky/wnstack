---
name: commit
description: "Make clean commits: one logical change each, a clear message, and nothing secret or accidental staged. Use when committing work or when asked to commit."
---

# Commit

1. Never commit to `main` or the repo's default branch. If you are on it, first create a branch named in Conventional Commits style, such as `feat/<topic>` or `fix/<topic>`. Changes reach the default branch only through a PR.
2. Run `git status` and `git diff --staged`. Stage only what belongs to this change. Never stage `.env` files, credentials, local settings, build output or editor files.
3. Make one logical change per commit. A refactor and a behavior change go in separate commits.
4. Run the fast checks the project has: format, lint, typecheck, and unit tests for the code you touched.
5. Run `python3 -I ${CLAUDE_SKILL_DIR}/../sec-check/scripts/precheck.py diff staged`. Fix every hit, or justify it, before you commit. If the surface list names code files, run **sec-check** with scope `staged`.
6. Write the message in [Conventional Commits](https://www.conventionalcommits.org) form: `<type>(<optional scope>): <description>`. The types are feat, fix, docs, style, refactor, perf, test, build, ci, chore and revert, for example `fix(billing): round invoice totals per line`. Keep the summary line under 72 characters, in the imperative and in lower case. Mark a breaking change with `!` after the type or scope, or with a `BREAKING CHANGE:` footer. Add a body when the why is not obvious: what was wrong, why this fix, and what it does not cover. Reference the spec (`specs/<id>`) or the issue in a footer. Never add an AI attribution trailer.
7. Never use `--no-verify`. Never amend or force-push shared history unless the user asked.
