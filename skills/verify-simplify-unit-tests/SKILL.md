---
name: verify-simplify-unit-tests
description: Review production behavior and changed unit tests, then edit the tests to remove redundancy, improve readability and cover significant gaps. Use when verifying and simplifying test coverage.
metadata:
  version: "1.0.0"
---

# Verify and simplify unit tests

Choose the smallest readable set of tests that protects meaningful behavior. For C# tests, read [unit-test-writer](../unit-test-writer/SKILL.md) once per task. Apply its conventions when reviewing or editing tests.

## Scope

Start with the tests the user named, or the current Git changes, including new files. Read the implementation and existing related tests. Judge expectations against the requirements and contract. Edit the tests by default. For an explicit review-only request, return findings instead.

## Decide what to keep

For each scenario, identify the behavior, the plausible regression it would catch and whether another test catches the same regression. Keep the main behavior, business rules, distinct alternatives, specified error handling and known regressions that still apply.

- Remove redundant inputs, repeated assertions, trivial accessors or delegations with no contract of their own, and tests of framework behavior. Skip internal implementation details without an observable consequence.
- Before deleting a case, theory row or assertion, identify what still detects its regression, or why that behavior needs no test. A shared implementation branch does not guarantee coverage of every supported mode. For example, if cancellation must block retries on each transport, keep a row per transport. Verify that an active token permits retry on the same error.
- Test nulls, empties, zeroes, limits and overflow when the contract, real data, a known fault or material risk requires it. Use values immediately around meaningful business thresholds. Avoid states ruled out by enforced upstream guarantees unless this layer has a separate handling obligation.
- Use line coverage as a clue. Do not require one test per method, statement or combination, or impose a fixed count.

## Improve the tests

- Keep each test focused on one scenario. Multiple assertions can describe the same outcome. Arrange only the data and substitutes needed to understand it.
- Prefer visible outcomes. Verify a collaborator interaction when that interaction is part of the contract. Check whether each assertion would fail for a specific fault.
- Parameterize genuinely shared scenarios when clearer. Avoid excessive helpers and extra cases added solely because parameterization makes them convenient.
- Remove redundant cases, merge duplicates, simplify setup and strengthen ineffective assertions. Add tests only for meaningful uncovered behavior.
- Keep production code intact. Report a production defect rather than changing the expectations to fit it. When a missing requirement affects a test, retain that case, explain the uncertainty and proceed with independent edits.

Run the affected tests and fix failures introduced by the edits. Report what changed, the distinct regression each new case protects, actual results and relevant unresolved questions. Leave suitable tests as they stand.
