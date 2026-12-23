# husarz-development changelog

## Unreleased

- Added `CS-ENUM-LOCATION` and `CS-RECORD-LAYOUT` for enum folders and one parameter per line in positional records.
- Updated `CS-ENUMS` to require implicit numbering and flag conflicts with bitmasks, stored data or published contracts before editing.
- Updated model selection across all workflows to GPT-6.3 Astra, GPT-6.2 Sol and GPT-6 Luna. Routine delegations start with the lead's Astra or Sol settings. Luna lookups and Małysz's reviews now default to `high`.
- Shared project rules, delegation, task records and verification across all four entry skills. Both direct reviews reuse the Development review rounds and report.
- Development and Review (with fixes) require an explicit choice before a substantial correction, even within the original scope.
- Before the first independent review, Development asks the user to approve the tested implementation and authorize both reviewers to start.
- Updated process logging guidance to use existing operation names and identifiers. An operation name suffices when no business or persisted run identifier exists.
- Specified lambda parameter names for single items and expressions involving several items.
- Added `CS-BOOL-NAMES` to require C# boolean variable and parameter names that read as yes/no questions in production code and tests.
- Clarified verb-first naming for methods that build or return queries.
- Clarified `GLOBAL-COMMENTS` to preserve comments verbatim when moving or reformatting code, update inaccurate comments and remove comments only on explicit request.
- Clarified how to place feature models by their direct consumers and when to use an API folder.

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
