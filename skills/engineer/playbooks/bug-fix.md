# Bug fix

1. Reproduce it. Write down the expected result, the actual result, and the smallest input that shows the difference.
2. Run the debug skill to find where the system first goes wrong.
3. If there is a cheap test target, use tdd. The test must fail first, for the right reason.
4. Grep every caller of the function you change. Fix the root cause once, in the shared code.
5. Rerun the reproduction and the nearby tests.
6. Report evidence that it failed before, evidence that it passes now, and the root cause in one sentence.
