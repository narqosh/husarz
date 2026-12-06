---
name: dotnet-implementation
description: Write, fix, or refactor C#/.NET production code in new or existing applications, following project conventions and verifying changed behavior.
metadata:
  version: "1.0.0"
---

# .NET Implementation

## Workflow

- Before editing code or the README, check the changelog for the application in scope. Treat the application as unreleased if the changelog is missing or records no release. This includes an empty changelog and numbered versions marked `Unreleased`.
- If the changelog records a release, use the latest released version as the production baseline, even when newer changes appear under `Unreleased`.
- Make the smallest complete change. Skip generic explanations and unrelated cleanup.
- Start with target code, relevant configuration, and one or two nearby examples. Expand inspection only to resolve a specific uncertainty; exclude generated files and migrations unless needed.
- Follow the current project's template conventions, architecture, dependencies, and formatting. Do not scaffold replacements for existing infrastructure.
- Keep convention searches within the project. When a project explicitly refers to a shared library or CI template, inspect the referenced version if it is available and within the authorized scope.

## Implementation

- Before the first release, implement the intended behavior and update affected callers together. Skip compatibility code for superseded, unreleased implementations.
- After a release, assess the impact on published contracts, persisted data, and existing consumers. Add compatibility handling only where the change affects released behavior.
- Preserve public contracts and side-effect order unless the task requires changes. Keep status, retries, errors, and metrics consistent.
- Keep orchestration readable and validation near the behavior it protects. Add helpers or abstractions only when they remove real complexity.
- Name private dependency fields after the full type in `_camelCase`, dropping the leading `I` for interfaces. For example, store `IConsumerControlService` in `_consumerControlService` and `IConnectorsRepository` in `_connectorsRepository`. If two fields share a type, add a qualifier that explains each role.
- Name methods so the caller can tell what they do from the call site. Use a specific verb and name the object when it is not already clear from the type. If a method name uses a broad term such as `Context`, `Handle`, or `Process`, check whether it identifies the actual operation. Prefer the shortest name that makes the behavior clear. Omit the `Async` suffix unless an interface or base class requires it.
- Write comments about business rules in plain language. Say when the rule applies and what happens, using familiar verbs and exact domain names where they help.
- Keep blank lines between property declarations in production models and entities.
- Use implicit numbering for enum members. Omit explicit sequential integer assignments.
- Pass cancellation tokens through I/O. Use injected `TimeProvider` when deterministic time matters or the service already uses it.

## EF Core queries

- Write database queries in LINQ whenever EF Core and the project's provider can translate the required operation. Keep filtering, grouping and aggregation on the server when the result should be bounded.
- Use raw SQL only when the required operation cannot be expressed as translatable LINQ. Check the provider translation and explain the specific limitation in the implementation handoff so reviewers can verify it.
- When counts depend on domain statuses, keep named collections of enum values for each category, such as processing and error statuses, visible in C# and use them in the LINQ predicates.

## EF Core migrations

- Treat existing migrations and their designer files as immutable, including before the first release. For each schema change, add a new migration.
- Generate each new migration, its designer file, and the updated model snapshot by running `dotnet ef migrations add <Name>` with the appropriate project, startup project, and context. Never write or patch these artifacts by hand or with a file-writing script.
- If scaffolding fails, fix the cause and rerun the CLI. If the CLI remains unavailable, report the blocker. Verify that the generated operations match the intended change and that earlier migrations are untouched.

## Errors and Logging

- Catch narrowly for contract translation, useful context, cleanup, partial-failure state, or intentional best-effort operations. Catch `Exception` only at boundaries or deliberate all-failure handling points.
- Preserve stack traces with `throw;`; never report success after required work fails. Let cancellation propagate unless explicitly represented by the result contract.
- Use structured logs with business identifiers and counts. Reuse scope helpers or `BeginScope`; avoid object dumps.

## README

- Describe current behavior and usage in the present tense. Before the first release, omit implementation history, comparisons with earlier behavior, and migration notes.
- After a release, mention a significant change from the released version when readers need to understand its impact or take action. Update the README for an internal refactor only if it affects documented behavior or usage.

## Verification

- Default to unit tests for EF Core query changes. When the task specifies unit tests only, inspect generated SQL offline if needed and keep PostgreSQL and SQLite integration tests out of scope.

- Add or update behavior-focused tests when behavior changes unless value is clearly low. Use `$unit-test-writer` when writing C# unit tests; it owns test conventions.
- Use `$test-case-designer` only when requested or complex behavior makes test selection unclear.
- Build the affected project and run focused tests when feasible. Report skipped checks and material risks. Do not broaden successful checks without a concrete reason.
