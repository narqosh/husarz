# husarz-development changelog

## Unreleased

- Shared project rules, task tracking and verification across Husarz modes.
- Updated model selection and reasoning effort for delegated tasks.
- Added approval before the first review and before substantial corrections.
- Added shared clean code rules with project overrides. They cover code locality, call sites, conversions, complexity, responsibilities, dependency injection and state changes. Refactoring requires a clear benefit. Test rules keep scenario inputs and outcomes visible.
- Refined naming, logging, comments and C# conventions. Added rules for storing enum names as text in database columns.
- Added rules for concise, plain-language application READMEs. Default to Polish and follow the language of existing documentation.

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
