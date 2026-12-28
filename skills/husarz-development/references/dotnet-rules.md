# .NET rules

## Implementation

- `CS-FIELDS` — Name private dependency fields after the full type in `_camelCase`, dropping the leading `I` for interfaces. For example, store `IConsumerControlService` in `_consumerControlService` and `IConnectorsRepository` in `_connectorsRepository`. Use the same convention for test doubles and the subject under test. If two fields share a type, add a qualifier that explains each role.
- `CS-LAMBDA-NAMES` — Use lowercase `x` when a lambda operates on one item, even if it checks several of its properties or compares a property with a captured value, as in `Where(x => x.Id == id)`. When several items play distinct roles in the same expression, use names that distinguish them, as in `requests.SelectMany(request => request.Deliveries, (request, delivery) => ...)`.
- `CS-BOOL-NAMES` — Name boolean variables and parameters, including those declared with `var`, so their names read as yes/no questions. Use `isManualResend` for a state, `hasPendingDelivery` for presence, or `shouldRetry` for a decision. Follow the same convention in tests and keep the usual underscore for private fields.
- `CS-CONSUMER-NAMES` — Name classes that consume messages from a broker with the `Consumer` suffix, for example `SendGreenItemConsumer`. Keep the entry-point method name expected by the messaging framework.
- `CS-ASYNC` — Omit the `Async` suffix on new methods and methods renamed within the approved scope, except when an interface or base class requires it. Preserve published names unless the approved change covers their compatibility impact.
- `CS-PROPERTIES` — Keep blank lines between property declarations in production models and entities.
- `CS-MODEL-SUMMARIES` — Do not add documentation comments above C# data models, DTOs, requests, responses, entities or records. This includes `<summary>`, `<param>` and all other XML documentation tags. Leave documentation of individual properties to the user. Preserve user-written property comments verbatim when editing, moving or formatting code.
- `CS-MODEL-CONSTRUCTORS` — When creating, extending or reviewing data models, DTOs, requests and responses, use one of two forms. Define every data property as a positional record parameter, or declare all properties explicitly in a class or record without user-defined constructors. Never mix positional parameters with additional data properties, even optional or `init` properties. Do not add constructor overloads that accept only part of the model. Exclude services, classes that receive injected dependencies and domain entities that require constructors to enforce invariants.
- `CS-ENUMS` — Declare enum members without explicit numeric values. Let C# assign values in declaration order. If implicit numbering would break a bitmask, stored data or a published contract, flag the conflict before changing the enum.
- `CS-ENUM-LOCATION` — Place each enum in the `Enums` subfolder of its owning feature or model folder. Match the namespace to the folder and update all references when moving an enum.
- `CS-RECORD-LAYOUT` — In a positional C# record, put each parameter on its own indented line, starting on the line after the opening parenthesis, even for short declarations.
- `NET-CANCELLATION` — Pass cancellation tokens through I/O.
- `NET-TIME` — Use injected `TimeProvider` when deterministic time matters or the service already uses it.

## EF Core mappings and queries

- `EF-ENUM-CONVERSION` — Apply `GLOBAL-ENUM-STORAGE` to every mapped enum property, including nullable enums. Use `.HasConversion<string>()` or an equivalent model-wide convention. Keep the property typed as an enum in C#.
- `EF-LINQ` — Write database queries in LINQ whenever EF Core and the project's provider can translate the required operation. Use raw SQL only when the required operation cannot be expressed as translatable LINQ. Include evidence of the provider's specific translation limitation in the handoff, such as a translation error or provider documentation for the version in use.
- `EF-SERVER-QUERY` — Keep filtering, grouping and aggregation on the server when the result should be bounded.
- `EF-STATUS-GROUPS` — When counts depend on domain statuses, keep named collections of enum values for each category, such as processing and error statuses, visible in C# and use them in the LINQ predicates.

## EF Core migrations

- `EF-MIGRATIONS` — For each schema change, add a new migration. Check its generated operations against the intended schema change and confirm in the diff that existing migrations and their designer files are untouched, including before the first release.
- `EF-SCAFFOLD` — Generate each new migration, its designer file, and the updated model snapshot by running `dotnet ef migrations add <Name>` with the appropriate project, startup project, and context. Record the command and its result in the task evidence. Never write or patch these artifacts by hand or with a file-writing script.
- `EF-SCAFFOLD-FAILURE` — If scaffolding fails, fix the cause and rerun the CLI. If the CLI remains unavailable, report the blocker.

## Errors and Logging

- `NET-CATCH` — Catch narrowly for contract translation, useful context, cleanup, partial-failure state, or intentional best-effort operations. Catch `Exception` only at boundaries or deliberate all-failure handling points.
- `NET-ERRORS` — Preserve stack traces with `throw;`; never report success after required work fails.
- `NET-LOGS` — Set shared identifiers once with a scope helper or structured `BeginScope` at the operation boundary. In that scope, including awaited calls to other services, omit those values from log message templates and arguments. Use structured properties for event-specific values such as a queue name. Keep object dumps out of logs.

## Verification

- `EF-QUERY-TESTS` — Default to unit tests for EF Core query changes. When the task specifies unit tests only, inspect generated SQL offline if needed and keep PostgreSQL and SQLite integration tests out of scope.

## C# unit tests

- `NET-TEST-FRAMEWORK` — Write tests using xUnit.
- `NET-TEST-ASSERTIONS` — Use Shouldly assertions. For an asynchronous failure, capture the action as `act` and await `act.ShouldThrowAsync<T>()`.
- `NET-TEST-MOCKS` — Use NSubstitute for test doubles. Use a custom fake when it makes the scenario clearer or the library cannot express the behavior.
- `NET-TEST-NAMES` — Name tests `MethodName_Condition_ExpectedResult`.
- `NET-TEST-LOCATION` — Put tests in the matching Tests project and mirror the production folders.
- `NET-TEST-SCOPE` — Exclude generated classes, classes marked `[ExcludeFromCodeCoverage]`, and database migrations from unit tests. Cover initialization through public behavior and omit constructor-only scenarios from the test plan. Do not add the attribute to avoid testing difficult code.
- `NET-TEST-CANCELLATION` — Pass `CancellationToken.None` unless the test exercises cancellation behavior.
- `NET-TEST-STRUCTURE` — Put `// Arrange` before the first setup statement, even for one line. Start with `// Act` when all setup is in the fixture. Mark assertions with `// Assert`, or use `// Act & Assert` when the action and assertion are inseparable.
- `NET-TEST-FIXTURE` — Initialize stable substitutes, default dependencies and the subject in the test-class constructor. Keep scenario-specific setup in the test. Pass decisive values explicitly to setup helpers, for example `SetupInvoiceCounts(requests: 10, successful: 7)`. For a theory, keep the varying inputs and expected results together in each data row.
- `NET-TEST-FORMATTING` — Group collaborator and subject fields together, followed by scalar or captured values. Leave one blank line between groups and none within each group. Keep consecutive setup declarations, assignments and object-initializer members together. Separate distinct assertion groups with one blank line. Split fluent substitute chains, long assertions and long multi-argument calls across lines.
- `NET-TEST-SUBSTITUTES` — When using NSubstitute, verify contract-relevant arguments and call counts with `Received(n)` and concrete values or `Arg.Is<T>()`. When arguments are immaterial, use the matching `WithAnyArgs` or `ForAnyArgs` helper. Omit stubs that only return the default completed task. Use `x` for a `Returns` argument lambda unless nesting needs clearer names.
- `NET-TEST-EXCEPTIONS` — When stubbing failures with NSubstitute, import `NSubstitute.ExceptionExtensions`. Stub asynchronous failures with `ThrowsAsync` and synchronous failures with `Throws`. Avoid `Returns(Task.FromException<T>(...))`.
- `NET-TEST-OPTIONS` — Derive configuration-dependent inputs and expected arguments from the options supplied to the subject. Reuse injected limits or constants instead of duplicating literals. Keep unrelated test data independent of settings.

## Models, configuration and integrations

- `CS-MODELS` — In solutions with Domain and Application projects, place process models, DTOs and domain entities in the Domain project under their owning feature or process. Application services, interfaces, commands and queries reference those types. Group models by the feature that uses them. Reserve API folders for types used directly by the API contract or transport. An internal model used by a feature service or repository belongs to that feature even when an endpoint starts the process. During review, trace the direct consumers of each added or moved model and verify its project, folder and namespace. Use Models for process data, Dtos for transfer objects and Entities for persisted domain entities. Keep models in directories separate from services and interfaces. Never declare a model in an interface file. A model in its own folder may contain several related nested models.
- `NET-OPTIONS` — Inject `IOptions<TOptions>` into consumers and read settings from its typed value. Bind the options at application startup. In Kubernetes, supply sensitive values through Secrets and ordinary settings through ConfigMaps.
- `NET-POLLY` — Route every outbound integration call through a Polly resilience pipeline assigned to its destination system. This applies to HTTP, SOAP, SMB and external SQL accessed through Dapper. Systems using the same protocol each use their own pipeline. Trace the actual call through the assigned pipeline, including when a shared client supplies it. Select strategies suited to the operation, including whether it can safely be retried. Exclude the application's internal database regardless of the access library.
