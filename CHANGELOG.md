# Husarz changelog

## Unreleased

- Split repository-overridable rules into global and .NET catalogs for implementation and review. C# test conventions now live in the .NET catalog. Test design and verification support any project language.
- Removed `dotnet-implementation` and `unit-test-writer` from the distribution. The installer manages four skills and releases ownership of previously installed copies of the removed skills.

- Added `husarz uninstall` to remove installed skills while preserving their sources in the clone.

## 1.0.0 - 2026-12-02

Initial release of Husarz for Codex.

### Added

- A ten-stage development workflow with plan approval, delegated implementation and testing, and two independent code reviews.
- An offline HTML report with plan history, decisions, accepted risks, and review findings. A local journal lets work resume in another chat.
- Five supporting skills for C#/.NET implementation, test design, unit test writing and review, and code formatting.
- Install and update commands for macOS and Windows.
