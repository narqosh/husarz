# Global rules

## Workflow

- `GLOBAL-RELEASE-STATUS` — Before editing code or the README, establish the release status of the affected application from its changelog. If the changelog is missing, empty, only lists unreleased work or conflicts with other evidence, check release tags, published packages or deployment records for that application. Record an uncertain status before making a decision that depends on compatibility.
- `GLOBAL-RELEASE-BASELINE` — When compatibility matters, compare the specific behavior, name or format being changed with the relevant released artifact or deployment. Cite the version and the affected contract in the plan or, for tasks without a plan, in the task record. A local change, commit or merge alone does not establish that the contract shipped.
- `GLOBAL-SCOPE` — Make the smallest complete change. Skip generic explanations and unrelated cleanup.
- `GLOBAL-INSPECTION` — Start with target code, relevant configuration, and one or two nearby examples. Expand inspection only to resolve a specific uncertainty; exclude generated files and migrations unless needed.
- `GLOBAL-CONVENTIONS` — Follow the saved task rules for the changed code. For Development use the rules approved with the plan. For choices those rules leave open, follow the project's templates, architecture, dependencies and formatting. Reuse existing infrastructure.
- `GLOBAL-FEATURE-FOLDERS` — Group files by the feature or business process that owns them. Within existing layers, use the same feature name and add role folders such as Models, Services or Repositories where needed. Place code in Common only when multiple features share it.
- `GLOBAL-SHARED-DEPENDENCIES` — Keep convention searches within the project. When a project explicitly refers to a shared library or CI template, inspect the referenced version if it is available and within the authorized scope.

## Implementation

- `GLOBAL-UNRELEASED` — Replace an unreleased implementation directly, including new features in products with earlier releases. Update its callers, tests and documentation together. Omit aliases, fallbacks and migrations for discarded drafts unless the user explicitly requires support for them.
- `GLOBAL-COMPATIBILITY` — Before adding compatibility handling, identify the affected consumers or persisted data and the released or deployed contract they depend on, or cite an explicit compatibility requirement. Reviewers flag compatibility code without that justification as out of scope.
- `GLOBAL-CONTRACTS` — Preserve public contracts and side-effect order unless the task requires changes. Keep status, retries, errors, and metrics consistent.
- `GLOBAL-ORCHESTRATION` — Keep orchestration readable and validation near the behavior it protects.
- `GLOBAL-ABSTRACTIONS` — Add helpers or abstractions only when they remove real complexity.
- `GLOBAL-METHODS` — Start method names with a familiar verb and, when needed, name the object it acts on. This includes private methods that build or return queries. For example, use `GetResendDeliveriesQuery` for a method that returns a query for deliveries to resend. Prefer a short domain name that makes the operation clear at the call site, such as `FindRequest` or `MarkDeliverySent`. Qualify broad verbs such as `Handle` or `Process` when their purpose is unclear.
- `GLOBAL-COMMENTS` — Preserve existing code comments unless the user explicitly requests their removal. Keep their wording verbatim when the logic stays the same, including when moving or reformatting code, unless the user asks for an edit. If a change makes a comment inaccurate, update it to describe the new behavior. When writing or updating code comments and documentation annotations, use plain language. When a method or field needs explanation, say what the method does or what the field represents. For a business rule, explain when it applies and what happens. Skip adding comments that only repeat the name.
- `GLOBAL-REPOSITORIES` — Put database queries and writes in repository classes for the feature. Services coordinate the process and may make small in-memory changes to a loaded entity, such as setting a status or failure reason. Persist through the repository or the project's existing unit of work.
- `GLOBAL-ENUM-STORAGE` — Store enum member names as text in every database column that holds an enum. Never store enum values as integers or numeric strings. When converting an existing column, map each stored number to its original member name and preserve nulls.

## Operations

- `GLOBAL-PROCESS-LOGS` — Use the Information level for the start of meaningful stages and for successful completion. When an operation has an existing domain or task name, use that name in the log scope. Include an existing business or persisted run identifier when available. Do not generate an identifier solely for logging. When no such identifier exists, the operation name is sufficient. When the logging context already supplies the identifier, render it in the console formatter and omit it from the event message. On failure, identify the stage and cause. Summarize batches with counts and log each event once.
- `GLOBAL-SECRET-GENERATORS` — When adding a deployment Secret or changing its keys, add or update the generator script alongside the deployment manifests for each affected environment. Take secret values at execution time and follow the project's secret-management tooling. Keep plaintext values out of source control and logs.

## Cancellation

- `GLOBAL-CANCEL-ERRORS` — Let cancellation propagate unless explicitly represented by the result contract.

## README

- `DOC-LANGUAGE` — Follow explicit language requirements. Otherwise, keep the language of the existing README. When creating a README, use the language of the application's existing documentation if it has one. Default to Polish.
- `DOC-STYLE` — Use plain language and keep the README concise. Explain what the application does, cover its important features, and include what readers need to get started and use it correctly. Omit implementation details and minor specifics that readers do not need for those purposes.
- `DOC-CURRENT` — Describe current behavior and usage in the present tense. Before the first release, omit implementation history, comparisons with earlier behavior, and migration notes.
- `DOC-RELEASED` — After a release, mention a significant change from the released version when readers need to understand its impact or take action. Update the README for an internal refactor only if it affects documented behavior or usage.

## Verification

- `GLOBAL-TEST-DESIGN` — Use `$test-case-designer` when requested or when complex behavior makes scenario selection unclear. Give it the applicable project rules.
- `GLOBAL-BEHAVIOR-TESTS` — Add or update tests for observable changes unless their value is clearly low. Assert required side effects and their order, such as saving before publishing. Verify logs only when they are a required outcome. If excessive mocking would hide the behavior, explain the gap and propose a higher-level test.
- `GLOBAL-VERIFY` — Build the affected project and run focused tests when feasible. When logic moves, reviewers (or the implementer in workflows without review) trace every place that still invokes the operation, including startup hooks and background jobs. For each call, identify what required behavior would be lost if it were removed. Require removal of redundant calls and verify the fix.
- `GLOBAL-STARTUP-VERIFY` — Plan the affected application's startup command and an existing project-specific readiness signal. After build and tests, start a fresh instance with local or test configuration and check its readiness within a time limit before reviewing the edits or completing cleanup. Verify expected visible content for a UI such as Swagger UI or a dashboard. For an application without a UI, check a suitable signal such as a readiness endpoint. Confirm the signal comes from the instance just started. Record the command, attempted check, and result, and stop processes started for the check. Repeat after changes that can affect startup. If startup fails, return the defect to implementation. If the environment prevents the check, report the missing prerequisite and mark startup unverified. For a library without a runnable host, record that the check does not apply.
- `GLOBAL-CHECK-REPORT` — Report skipped checks and material risks.
- `GLOBAL-CHECK-SCOPE` — Do not broaden successful checks without a concrete reason.
