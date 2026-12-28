---
name: verify-simplify-unit-tests
description: Review production behavior and changed unit tests, then edit the tests to remove redundancy, improve readability and cover significant gaps. Use when verifying and simplifying test coverage.
metadata:
  version: "1.1.0"
---

# Verify and simplify unit tests

In Husarz, use the approved test rules for the language and project under review, including rechecks after fixes. For standalone use, follow the user's instructions. Where those instructions or rules leave a choice open, follow nearby tests for the framework, assertion library, naming and layout.

## Scope

Start with the tests the user named, or the current Git changes, including new files. Read the implementation and existing related tests. Judge expectations against the requirements and contract. Edit the tests by default. For an explicit review-only request, return findings instead.

## Decide what to keep

For each scenario, identify the behavior, the plausible regression it would catch and whether another test catches the same regression. Keep the main behavior, business rules, distinct alternatives, specified error handling and known regressions that still apply.

- Remove redundant inputs, repeated assertions, trivial accessors or delegations with no contract of their own, and tests of framework behavior. Skip internal implementation details without an observable consequence.
- Remove constructor tests that only check successful construction, direct assignments, trivial defaults or behavior inherited from a framework or base class, such as UUIDv7 generation. Keep coverage of meaningful validation, invariants and required effects of construction.
- Before deleting a case, parameterized example or assertion, identify what still detects its regression, or why that behavior needs no test. A shared implementation branch does not guarantee coverage of every supported mode. For example, if cancellation must block retries on each transport, keep a case per transport. Verify that an uncancelled request permits retry on the same error.
- Test nulls, empties, zeroes, limits and overflow when the contract, real data, a known fault or material risk requires it. Use values immediately around meaningful business thresholds. Avoid states ruled out by enforced upstream guarantees unless this layer has a separate handling obligation.
- Use line coverage as a clue. Do not require one test per method, statement or combination, or impose a fixed count.

## Improve the tests

- Keep each test focused on one scenario. The decisive inputs, action and expected outcome should be clear from the test and any data row. Group related assertions. When extracting routine setup, pass scenario values explicitly. Allow repetition when it makes the case easier to read.
- Check that expectations come from the contract. A test that calculates its expected result with the production logic can repeat the same defect. Isolate time, randomness and mutable state when they affect the result.
- Prefer visible outcomes. Verify interactions and their order when the contract requires them, for example persistence before publication. Verify logs only when they are a required outcome. If excessive mocking obscures the behavior, identify the gap and suggest a higher-level test.
- Parameterize genuinely shared scenarios when clearer. Avoid excessive helpers and extra cases added solely because parameterization makes them convenient.
- Remove redundant cases, merge duplicates, simplify setup and strengthen ineffective assertions. Add tests only for meaningful uncovered behavior.
- Keep production code intact. Report a production defect rather than changing the expectations to fit it. When a missing requirement affects a test, retain that case, explain the uncertainty and proceed with independent edits.

Run the affected tests with the project's runner and fix failures introduced by the edits. Report what changed, the distinct regression each new case protects, actual results and relevant unresolved questions. Identify any applicable rule lacking evidence as unverified. Leave suitable tests as they stand.
