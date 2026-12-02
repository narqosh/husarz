---
name: test-case-designer
description: Design test cases for a class, method, handler, service, or feature by reading the provided code and identifying valuable scenarios, edge cases, failure paths, and non-testable areas before writing tests. Use when Codex needs to decide what should be tested, what should be skipped, how to prioritize coverage, or how to turn C# implementation logic into a focused test plan.
metadata:
  version: "0.1.0"
---

# Test Case Designer

Read the target code first. Do not infer cases from names unless no code was provided.

For standalone test-planning requests, design tests only and use the output format below. When supporting an authorized implementation or test-writing task, use this analysis internally and continue that task without stopping for a separate plan or approval.

## Workflow

1. Identify public behavior, contracts, branches, side effects, and collaborators.
2. Separate valuable behavior from implementation detail.
3. Map branches into equivalence groups and keep one representative test per group unless contract risk requires more.
4. Propose the smallest test set that gives real confidence and covers all meaningful outcomes when feasible.
5. Call out skipped, deprioritized, or higher-level cases.

## Prioritize

- Business rules, validation, branching, error paths, observable side effects.
- Boundary values plus relevant null, empty, and malformed inputs.
- Configuration, time/date, retry, randomness, and external-state behavior when outcomes change.
- Dependency failure paths only when observable or part of the contract.
- Branch/outcome coverage of each public method, but with minimal redundancy.

## Design Rules

- Prefer behavior-focused tests over line-by-line coverage.
- Group scenarios by responsibility, not code order.
- If two tests prove the same behavior, keep the stronger one.
- If one test is enough, say so.
- If multiple public methods have equivalent flow/contract, keep test-case naming and condition phrasing symmetric across those methods (same structure, only method/domain word changes).
- Target this bar: fully cover meaningful class behavior with the fewest useful tests; do not chase mechanical coverage.
- For each proposed case, justify why it is necessary and which unique branch/contract it covers.
- If code is mostly plumbing, recommend fewer tests or no unit tests.
- If code is over-mocked or hard to test, say so and suggest integration or higher-level coverage.
- If responsibilities are mixed, call out the design problem instead of compensating with brittle tests.
- If production code defines an explicit finite set that drives behavior (for example HashSet<Status>, enum whitelist/blacklist, switch over enum values, or named category lists), include coverage for every member unless you explicitly prove and document why one representative is sufficient.
- Do not collapse explicit status/category sets into a single representative case when regression risk is tied to membership in that set.

## Skip Or Deprioritize

- Classes marked `[ExcludeFromCodeCoverage]` or generated classes; do not propose unit tests for them.
- Trivial pass-through code, logger assertions, framework behavior.
- Constructor tests. Do not propose constructor test cases.
- Private methods except through public behavior.
- Duplicate cases that only change filler data.
- Mapper, repository, or dependency internals covered elsewhere.

## Output Format

For standalone test-planning requests, return only:

1. `List of test cases`: grouped by behavior/responsibility; each case must be necessary and non-duplicative.
2. `Risks`: important high risk description (optional, add it only if its really needed)

Format each case as:

- `MethodName_WhenCondition_ExpectedResult`
  Short description of the behavior being verified.

`ExpectedResult` is a placeholder, not a required literal token. Prefer outcome verbs like `Returns...`, `Unblocks...`, `Throws...`, `Saves...`.

## Calibration

The goal is maximal useful confidence with minimal tests, not a bloated checklist.
