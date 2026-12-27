# Refactor

1. State what gets simpler and how you will know: fewer lines, layers or call sites, with the same behavior.
2. Pin the behavior first, with existing tests or a characterization test on the public surface.
3. Subtract before you add. Delete dead code and wrappers with one caller first.
4. Move in small steps. The tests pass after every step. Commit each step.
5. If you replace an API, migrate every caller and delete the old API in the same change.
6. No behavior change rides along. A bug found mid-refactor gets its own commit.
7. Goldfish the whole refactor with the `quality` lens, not just the last commit: `git diff <start>` plus untracked files. `<start>` is the commit before the first step.
