# Ship

1. Review the diff with goldfish, using the `quality` lens, plus `conformance` when a spec exists.
2. If the diff touches a trust boundary, run sec-check.
3. Run the project's build, lint and tests. Report the summary, not the whole log.
4. Commit with the commit skill, one logical change per commit.
5. Write the PR description in four parts: Why, What changed, How it was verified, Risks. Link the spec if there is one.
6. Push and open the PR only when the user asked for it.
