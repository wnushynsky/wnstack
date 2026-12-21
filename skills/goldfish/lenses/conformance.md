# Lens: conformance

Judge the diff against its spec. Read the spec first, then the whole diff, then the code around it.

Mark each requirement (R#) and acceptance check (A#) as **met**, **partly met** or **not met**, citing the `file:line` or test that shows it. "Partly met" and "not met" are findings.

Then check the reverse. Any change in the diff that no requirement, plan unit or Decisions log entry explains is a scope finding.

Check that the plan units marked done match the code. A ticked box with no matching change is a P1.

Do not reargue the spec's design. If the spec itself is wrong, report one finding that says so and why.

If the target is the current code rather than a diff (a drift check), do the same against the files the spec names. Report only differences.
