# Lens: readiness

Could an engineer or an agent build this without asking anyone a question? Check against the repository, not only the text.

- Every file, function, table, endpoint and config key it names exists, or is marked as new. Open them.
- Each plan unit says what changes and ends in a check that can be run.
- Each requirement maps to at least one acceptance check, and each check can be run: a command, a test, or an observable result.
- Edge cases and errors have a stated behavior.
- External contracts it relies on (APIs, library behavior, platform limits) are verified or tagged `[UNVERIFIED]`.
- Ordering dependencies between units are explicit.

Do not judge code. Nothing is built yet unless the target says otherwise.
