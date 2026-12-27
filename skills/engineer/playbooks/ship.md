# Ship

1. Review everything being shipped with goldfish, not just the last commit: `git diff <base>` plus untracked files. `<base>` is the merge base of `HEAD` and the branch the PR will target: by default the remote default branch (such as `origin/main`), or the local one if there is no remote. If there is no merge base, stop and say so. Use the `quality` lens, plus `conformance` when a spec exists.
2. If that diff touches a trust boundary, run sec-check with scope `since <base>`.
3. Run the project's build, lint and tests. Report the summary, not the whole log.
4. Commit with the commit skill, one logical change per commit.
5. Write the PR description in four parts: Why, What changed, How it was verified, Risks. Link the spec if there is one.
6. Push and open the PR only when the user asked for it.
