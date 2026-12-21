# Lens: design

Judge whether this is the right thing to build, in the simplest shape.

- **Premise.** Does the stated problem actually call for this solution? Name the assumption it rests on and whether the code supports it.
- **Simpler option.** Is there a smaller design that meets every requirement, such as reusing existing code, using the standard library, a config change, or deleting something instead? Name it concretely.
- **Scope.** Anything beyond the requirements: options, abstractions, generality, code "for later". Each one is a finding.
- **Data shape.** Are the core types and their ownership clear? Can illegal states be represented?
- **Failure modes.** What happens on bad input, partial failure, retry, concurrency and rollback? Each one left unmapped is a finding.
- **Alternatives.** Were real alternatives weighed, and do the reasons for rejecting them hold?

Do not redesign for taste. Each finding names the requirement or the failure it affects.
