# Husarz changelog

## Unreleased

- Added Fix for direct tasks, Clean code for approved cleanup and two review modes with optional fixes.
- Updated how Husarz selects subagents and reasoning effort, verifies changes and requests approval.
- Refined coding conventions and C# model guidelines. Husarz now requires storing enum names as text in database columns.
- Added rules for concise, plain-language application READMEs. Default to Polish and follow the language of existing documentation.

## 1.2.0 - 2026-12-07

- Planning now asks the user to choose full, minimum, or no unit test changes before plan approval.
- Each new plan links to its own versioned rules file. Implementation and both reviews use the approved file, including after a task resumes.
- The default startup verification rule requires Pudzian to check a fresh instance of the affected application after build and tests, and record its readiness result before review.
- On the first writable run, Husarz adds `/.husarz/` to the project's root `.gitignore` before creating local task files.

## 1.1.0 - 2026-12-06

- Added global and .NET rule catalogs for implementation and review. Projects can customize them in `.husarz/rule-overrides.md`. Test design and verification now support any project language.
- Moved C# implementation and unit test guidance into the rule catalogs. The installer now manages four skills and releases ownership of existing copies of `dotnet-implementation` and `unit-test-writer`.
- Added `husarz uninstall` to remove installed skills while preserving their sources in the clone.
- Added opt-in automatic context handoff on supported clients. Task reports now display the project directory name.

## 1.0.0 - 2026-12-02

Initial release of Husarz for Codex.

### Added

- A ten-stage development workflow with plan approval, delegated implementation and testing, and two independent code reviews.
- An offline HTML report with plan history, decisions, accepted risks, and review findings. A local journal lets work resume in another chat.
- Five supporting skills for C#/.NET implementation, test design, unit test writing and review, and code formatting.
- Install and update commands for macOS and Windows.
