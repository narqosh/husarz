---
name: unit-test-writer
description: Write, update, or review C# unit tests using xUnit, NSubstitute, Shouldly, and behavior-focused testing conventions.
metadata:
  version: "1.0.0"
---

# Unit Test Writer

Use `xUnit`, `NSubstitute`, and `Shouldly`. Match local style only when it is clean, behavior-focused, and compatible with these rules.

Read [verify-simplify-unit-tests](../verify-simplify-unit-tests/SKILL.md) once per task. Apply its criteria when selecting scenarios and when reviewing the resulting tests for duplicate coverage, unnecessary setup, and assertions that would miss a regression. Keep this review within the requested scope.

## Required Defaults

- Name tests as `MethodName_Condition_ExpectedResult`.
- Put tests in the matching `Tests` project and mirror production folders.
- Use `CancellationToken.None` unless the test explicitly verifies cancellation behavior.
- Prefer behavior-focused tests over mock-heavy implementation tests.
- Do not verify logging unless logging is a business requirement.
- Do not create or retain unit tests for classes marked `[ExcludeFromCodeCoverage]` or generated classes.
- Do not add unit tests related to database migrations.
- When unit tests require excessive mocking, explain the gap and recommend integration or higher-level coverage. Do not add `[ExcludeFromCodeCoverage]` merely because code is hard to unit test.

## Test Structure

- Place `// Arrange` before the first setup statement in every test that prepares data, configures a substitute, or constructs its subject, even when setup is a single line. When all setup is in the fixture, start with `// Act`. Mark the outcome with `// Assert`, or use `// Act & Assert` for an inseparable action and assertion.
- Initialize stable shared substitutes, default dependencies, and SUT in the test-class constructor. Keep scenario-specific setup inside each test.
- Use helpers only when they improve readability.
- Do not put empty lines between consecutive declarations or assignments in constructor/setup blocks or between object-initializer assignments.
- In `// Assert`, separate assertion groups with one empty line.

Field naming and layout:
- Name private dependency fields after the full type in `_camelCase`, dropping the leading `I` for interfaces. For example, store `IConsumerControlService` in `_consumerControlService` and `IConnectorsRepository` in `_connectorsRepository`. If two fields share a type, add a qualifier that explains each role. Apply the same naming to substitutes and the subject under test.
- No empty lines inside the same field group.
- One empty line between groups only: collaborators/dependencies/services/repos/SUT, then scalar/captured values (`DateTime`, `int`, `long`, `List<>`, etc.).

## NSubstitute Rules

- Prefer substitutes over custom fakes. Use a fake only when it is clearer or NSubstitute cannot express the behavior.
- With `Received(x)`, assert argument values that matter:

~~~csharp
dependency
    .Received(1)
    .Save(Arg.Is<Model>(x => x.Id == expectedId));
~~~

- Avoid `Arg.Any<T>()` for core behavior. If argument values are irrelevant, use `ReceivedWithAnyArgs()`, `DidNotReceiveWithAnyArgs()`, or `ThrowsAsyncForAnyArgs(...)`.
- Do not add default async stubs that only return completed tasks for substitutes (for example `.Returns(Task.CompletedTask)` on `Task` methods) unless a specific test requires overriding default behavior.

- If a method both persists data and publishes a message, assert persistence first, then publish interactions.
- In `Returns(...)` argument lambdas, use `x` unless nested lambdas need clearer names:

~~~csharp
.Returns(x => x.Arg<IssueInvoiceRequest>());
~~~

## Async Exception Rules

- Capture async exception actions as `act` and assert with `ShouldThrowAsync<T>()`:

~~~csharp
// Act
var act = () => _metricsService.UpdateMetrics(CancellationToken.None);

// Assert
await act.ShouldThrowAsync<InvalidOperationException>();
~~~

- Use `ThrowsAsync(...)` for failures from `Task`-returning members and `Throws(...)` for synchronous
  failures. Never use `Returns(Task.FromException<T>(...))`. Add
  `using NSubstitute.ExceptionExtensions;` when using these helpers:

~~~csharp
dependency
    .SomeAsyncCall(args)
    .ThrowsAsync(new InvalidOperationException("error"));
~~~

## Options and Configuration

- When behavior depends on configuration, derive expected arguments and relevant fixture data from the mocked options used by the SUT.
- Do not repeat raw literals for option/constant/injected values such as date ranges, buffers, retry counts, limits, or thresholds.
- Apply mocked settings only where behavior depends on them. Do not tie unrelated test data to config for cosmetic consistency.

## Formatting

Split fluent substitute chains across lines:

~~~csharp
_issueInvoiceRequestRepository
    .GetSuccessfullySentNotConfirmedRequests(fromDate, toDate, CancellationToken.None)
    .Returns([confirmedRequest]);
~~~

Use the same style for `Received(...)`, `DidNotReceive(...)`, `Returns(...)`, `Throws(...)`, and `ThrowsAsync(...)`.

Keep multiline assertions readable:

~~~csharp
_serviceDbContext.IssueInvoiceRequests
    .Any(x => x.InvGuid == "InvGuid1")
    .ShouldBeTrue();
~~~

Do not collapse long `Any(...)` assertions into one line.

Split long multi-argument calls:

~~~csharp
var entity = BuildEntity(
    "InvGuid1",
    IssueInvoiceStatus.SendingFailed,
    BuildReceivedJsonRequest("InvGuid1"),
    toDate);
~~~
