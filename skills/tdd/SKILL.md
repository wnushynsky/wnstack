---
name: tdd
description: "Failing test first, then the fix. Use when fixing a bug that has a cheap local test target, or when the user asks for TDD, a failing test or a regression test. Skip it when the only test path is slow, flaky or needs heavy infrastructure."
---

# TDD

1. Pin the bug down: the expected behavior, the actual behavior, and the smallest input that shows it.
2. Pick the narrowest existing test file for that code path. Follow its style and helpers.
3. Write one test that asserts the intended behavior through the public surface.
4. Run it. It must fail, and for the reason you expect. If it passes, or fails for another reason, the test is wrong. Fix the test first.
5. Make the smallest production change that makes it pass. Fix the root cause (principle-fix-root-causes).
6. Run the test and its neighbors again.

If there is no practical test path, use the closest check you can run instead, such as a script, a curl call, or a CLI call with expected output, and say why there is no test. No test beats a bad test. A bad test mostly tests mocks, depends on timing, or mirrors the implementation.

Report the test, how it failed before the fix, that it passes after, and anything else you ran.
