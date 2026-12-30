# husarz-development changelog

## Unreleased

- Shared project rules, task tracking and verification across Husarz modes.
- Updated model selection and reasoning effort for delegated tasks.
- Apply `$clean-code-separations` before testing, including after corrections. Verify formatting and each saved rule against the tested snapshot before requesting implementation approval. Require approval before the first review and before substantial corrections.
- Refined development and verification rules for code, tests, and documentation. Reviews reject bare names like `Run` and require names that describe the domain action, such as `CheckAndSendDailyReminder`. Externally required entry-point names are exempt. Log messages must explain actions and outcomes in plain language.
- Require a separate user decision before adding legacy support and define feature folders and a dedicated `tests/` directory for dashboard frontends.
- Require the common entity base in .NET projects that use it, with explicit agreement for exceptions. Limit EF Core context data access to `DbSet` properties and keep queries in repositories.
- Require repository implementations and contracts to use the owning feature's `Repositories` folder. Plans and reviews identify the matching path in each layer.
- Name read interfaces backed by an internal cache with the `Reader` suffix.

## 1.2.0 - 2026-12-07

- Planning now asks the user to choose full, minimum, or no unit test changes before plan approval.
- Each new plan links to its own versioned rules file. Implementation and both reviews use the approved file, including after a task resumes.
- Added `GLOBAL-STARTUP-VERIFY` to plan and check application readiness before review, and to repeat the check after fixes that can affect startup.
- The project rules helper ensures the root `.gitignore` excludes `/.husarz/` before creating local project files.

## 1.1.0 - 2026-12-06

- Added global and .NET rules for implementation, testing, and review. Projects can customize them in `.husarz/rule-overrides.md`.
- On supported clients, users can request automatic handoff across tasks. Unfinished work then resumes in a new chat when context usage exceeds 60%.
- Task reports display the project directory name below the Husarz logo.

## 1.0.0 - 2026-12-02

### Added

- A ten-stage workflow with versioned plans and explicit approval before implementation. Kubica investigates, Pudzian implements and tests, and Kopernik and Małysz review independently.
- An offline HTML report that tracks progress, plan revisions, decisions, risks, and review findings in the task language.
- A local journal with checkpoints for resuming interrupted tasks and handing work over to a fresh chat.
