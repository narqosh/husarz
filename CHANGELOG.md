# Husarz changelog

## Unreleased

- Added Husarz Fix for direct tasks, Clean code for approved cleanup and two review modes with optional fixes.
- Updated subagent selection and reasoning effort. Development applies `$clean-code-separations` before testing and verifies formatting and each saved rule before requesting implementation approval.
- Updated coding, testing, review, and documentation rules across Husarz modes. Method names must describe the domain action, and bare names such as `Run` are reserved for externally required entry points. Log messages must explain actions and outcomes in plain language.
- Require a separate user decision before adding legacy support and define feature folders and a dedicated `tests/` directory for dashboard frontends.
- Require the common entity base in .NET projects that use it, with explicit agreement for exceptions. Limit EF Core context data access to `DbSet` properties and keep queries in repositories.
- Require repository implementations and contracts to use the owning feature's `Repositories` folder. Plans and reviews identify the matching path in each layer.
- Name read interfaces backed by an internal cache with the `Reader` suffix.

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
