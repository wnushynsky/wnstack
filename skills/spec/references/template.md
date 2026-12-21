---
id: <slug>
status: draft
created: <YYYY-MM-DD>
baseline:
baseline_untracked: []
---

# <Title>

## Goal

<One paragraph: the outcome, who it is for, and why now.>

## Context

<What a newcomer must know: current behavior, relevant files as paths, constraints, prior decisions. Give each fact its source.>

## Requirements

- **R1** <A testable statement, using MUST or SHOULD.>

## Non-goals

- <What is explicitly out of scope.>

## Design

### Data

<The core types and shapes, what owns them, and what is stored versus derived.>

### Flow

<How the pieces interact. Add a short diagram if it helps.>

### Errors and edge cases

<Behavior on bad input, partial failure, retry and concurrency.>

### Alternatives

- <Option>: rejected because <reason>.

## Plan

- [ ] **U1** <What changes.> `path/to/file` (create | modify | delete). Check: `<command>` gives <expected result>.

## Acceptance

- **A1** (R1) Given <state>, when <action>, then <result>. Verify: `<command or observation>`.

## Risks and assumptions

- [UNVERIFIED] <A claim about an outside system.> Verify by <how>.
- [ACK] <An accepted risk.> Accepted by <who>, because <why>.

## Decisions log

- **D1** <YYYY-MM-DD> <The decision.> Reason: <why>.

## Open questions

- <The question.> Decided by: <who>.
