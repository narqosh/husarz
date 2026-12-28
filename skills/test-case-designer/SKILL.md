---
name: test-case-designer
description: Design test cases before implementation or test writing in any language. Use when selecting scenarios, prioritizing coverage, or deciding which behavior needs a higher-level test.
metadata:
  version: "1.1.0"
---

# Test Case Designer

Read the target code, its contract and nearby tests. In Husarz, follow the test rules supplied for the task. For standalone work, follow the user's instructions. Use the project's conventions where those rules or instructions leave a choice open.

For standalone test-planning requests, design tests only and use the output format below. When supporting an authorized implementation or test-writing task, use this analysis internally and continue that task without stopping for a separate plan or approval.

## Workflow

1. Identify public behavior, contracts, branches, side effects, and collaborators.
2. Separate valuable behavior from implementation detail.
3. Group cases by the regression they detect. Keep separate cases when the same branch serves independently required behaviors.
4. Propose the smallest test set that gives real confidence and covers all meaningful outcomes when feasible.
5. Call out skipped, deprioritized, or higher-level cases.

## Prioritize

- Business rules, validation, branching, error paths, observable side effects.
- Boundary values plus relevant null, empty, and malformed inputs.
- Configuration, time/date, retry, randomness, and external-state behavior when outcomes change.
- Dependency failure paths only when observable or part of the contract.
- Distinct observable outcomes of the public interface.

## Design Rules

- Describe one observable scenario per case. Identify the decisive input or precondition, the action and the expected outcome, including required side effects. Specify fixed time or other controlled inputs when needed for repeatability.
- Group scenarios by responsibility, not code order.
- If two tests prove the same behavior, keep the stronger one.
- If one test is enough, say so.
- Use consistent scenario names for public operations with equivalent behavior.
- For each proposed case, identify the regression it would catch.
- If code is mostly plumbing, recommend fewer tests or no unit tests.
- If code is over-mocked or hard to test, say so and suggest integration or higher-level coverage.
- If responsibilities are mixed, call out the design problem instead of compensating with brittle tests.
- When a finite set such as a list of supported statuses drives behavior, cover each member whose accidental removal would break the contract. Document why a representative suffices if you group members.

## Skip Or Deprioritize

- Code excluded by the applicable test rules.
- Trivial pass-through code, routine initialization and framework behavior. Test logging only when the log itself is a required outcome.
- Private methods except through public behavior.
- Duplicate cases that only change filler data.
- Mapper, repository, or dependency internals covered elsewhere.

## Output Format

For standalone test planning, return a list of cases grouped by behavior. Use the applicable naming rule. Where none is specified, follow nearby tests or describe the scenario and expected outcome in plain language. For each case, state the distinct regression it would catch. Include a risks section only for material gaps.
