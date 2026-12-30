![Husarz — a winged rider and red lance framed by feathers and armor](docs/assets/husarz-banner.svg)

# Husarz

Husarz coordinates development, direct fixes, independent reviews and code cleanup in Codex. Each task has a local journal tied to its checkout. Fixes, reviews and cleanup can store the journal privately outside worktrees.

## Installation

Husarz runs in Codex on **Windows and macOS**. A per-user installation requires Git, Python 3.9 or later, and a Codex client with skill and subagent support. Clone the repository into a directory that will remain on the computer.

The installer places nine skills in `~/.agents/skills` and four profiles in the Codex user's `agents` directory (normally `~/.codex/agents`). If `CODEX_HOME` is set, the installer uses its `agents` subdirectory. Windows supports installation without WSL, Developer Mode, or administrator privileges.

RTK and Caveman are optional. The installer lists missing add-ons and links to their repositories.

**Windows (PowerShell)**

```powershell
git clone https://github.com/narqosh/husarz.git
cd husarz
.\husarz.cmd install
```

**macOS (Terminal)**

```sh
git clone https://github.com/narqosh/husarz.git
cd husarz
./husarz install
```

## Choosing a skill

Start a task with the skill that matches the intended outcome.

| Skill | Workflow | HTML report |
|---|---|---|
| `$husarz-development` | Approve a plan, implement, test and approve the first review. | Yes |
| `$husarz-fix` | Delegate the requested task and verify project rules and clean code without independent review. | No |
| `$husarz-review-with-fixes` | Review existing changes, correct accepted defects and verify fixes. | Yes |
| `$husarz-review-without-fixes` | Review existing changes and return findings without editing or formatting. | Yes |
| `$husarz-clean-code` | Inspect conventions, approve the proposed cleanup and verify the result without independent review. | No |

Both Review skills and Clean code use staged, unstaged and new nonignored files by default. An explicit scope takes precedence. With no changes or target, Husarz asks for a scope. All entry skills use the [shared instructions](skills/husarz-development/references/common.md) bundled with Development.

### Writing documentation

[`$simple-documentation`](skills/simple-documentation/SKILL.md) writes, simplifies and reviews technical documentation. It works independently and as part of Husarz README tasks.

```text
$simple-documentation Simplify the setup section of README.md. Keep the prerequisites and show how to check that the service started.
$simple-documentation Review the deployment guide against the current configuration. Report any missing steps or incorrect defaults.
```

An explicit language requirement takes precedence. Otherwise, edits keep the document's language. New files follow the application's documentation for the same audience and default to Polish.

The skill checks instructions and examples against available project sources. A final editing pass checks that the wording preserves conditions, limits and warnings. Review requests produce findings and suggested corrections without changing files.

### Husarz Fix

```text
$husarz-fix Preserve the active filters when exporting orders to CSV.
```

Husarz Fix takes its scope from the request and also works in a clean checkout. Husarz selects the subagent and reasoning effort for each assignment. Kubica investigates when needed. Pudzian implements the change, checks the code structure and formatting, and runs the relevant tests.

Husarz verifies the result against the saved rules and reports any gaps in chat. Husarz Fix skips plan approval and independent review.

### Reviewing existing changes

```text
$husarz-review-without-fixes Check the current changes for regressions.
$husarz-review-with-fixes Review the order export and fix confirmed defects.
```

Either command starts Kopernik and Małysz on the same snapshot at stage 8. The report marks stages 1–7 skipped and omits the empty plan section. The findings-only skill stops after reconciliation. The other skill follows the same [review and fixes procedure](skills/husarz-development/references/review.md) as Development. Routine corrections proceed automatically. If a correction leaves a defect in the staged changes, the report keeps it open and identifies the user's next step. Before a substantial change, Husarz explains the defect, consequences, proposed edits and alternatives and waits for an explicit choice.

### Cleaning up existing code

```text
$husarz-clean-code Check the order models and their consumers against project conventions.
```

Husarz saves a numbered analysis, presents it in chat and waits for approval. The proposal can include moving misplaced models, separating responsibilities, updating references and formatting. Only approved changes proceed. The final check covers behavior and compliance with the saved rules. The standalone `$clean-code-separations` skill remains limited to whitespace.

### Starting development

Start a new Codex chat in the project repository and describe the task.

```text
$husarz-development Add a CSV export for orders. Apply the active filters and preserve the table's column order.
```

After inspecting the current behavior, Husarz presents the full `Plan v1` in chat. The plan opens with a short summary (TL;DR). It lists user requirements, repository findings with sources, and assumptions that can be corrected. It also covers implementation steps, checks, acceptance criteria, and risks.

Explicit approval of the current version, such as **“Approve Plan v1”**, authorizes implementation. If feedback changes the first plan, Husarz presents `Plan v2` for approval. Later changes to agreed behavior, scope, acceptance criteria, accepted risk, or maintenance obligations also require a new approval.

## Updates and removal

### Updating

On either platform, run the update command from any directory.

```text
husarz update
```

The command fetches changes from the retained clone's tracked branch and refreshes the skills and profiles in the location recorded during installation. Resolve local changes in the clone first. If the installer reports a conflict, it identifies the file or directory. To keep a customized skill or profile, move it aside before retrying. After moving the clone, rerun the install command from its new location.

If the shell cannot find `husarz`, add the directory printed by the installer to the user's `PATH`. On macOS with the default zsh shell, add `export PATH="$HOME/.local/bin:$PATH"` to `~/.zprofile`. On Windows, open **Edit environment variables for your account** and add `%USERPROFILE%\.local\bin` to the user `Path`. Open a new terminal after making the change.

### Removing installed skills

`husarz uninstall` removes the installed Husarz skills from `~/.agents/skills`. The source files stay in the clone. The command can also run from the clone as `./husarz uninstall` on macOS or `.\husarz.cmd uninstall` on Windows, including for older installations that linked skills to the clone.

The installer tracks ownership, so personal skills are preserved even when their names match a bundled skill. If an installed skill contains local edits, the command reports its path before removing any skills. Move the customized directory aside and rerun the command. The installed launcher and agent profiles remain available. Subsequent updates refresh the profiles. Running `install` from the clone restores the skills.

## Repository rules

Repository rules define how code, tests, and documentation should be written and reviewed. [Global rules](skills/husarz-development/references/global-rules.md) apply across languages. The built-in [clean code rules](skills/husarz-development/references/clean-code-rules.md) guide implementation and review in every mode. [.NET rules](skills/husarz-development/references/dotnet-rules.md) add conventions for .NET work.

The clean code rules cover responsibilities, dependency injection, state changes and readability. Size guidelines help identify code worth a closer look. For example, a method longer than 50 lines warrants inspection. A proposed split must explain what makes the method hard to follow and how the change helps. A cohesive mapping can stay intact.

Development creates `.husarz/rule-overrides.md` for project-specific changes. The other skills read existing overrides or use the defaults. Use an existing rule ID to change its instruction, set it to `off` to disable it, or add a new ID for a team convention. For example, a project that uses NUnit can override the default test framework with one line.

~~~markdown
- `NET-TEST-FRAMEWORK` — Use NUnit.
~~~

## Working language

The first substantive task request sets the language of the conversation, plan, and report. Husarz records that language in the journal and restores it on resume. An explicit request can change the language.

The plan file, chat, and report carry the same plan content. Technical journal entries and messages between agents are in English.

## Subagents

| Avatar | Name in chat and reports | Responsibility |
|:---:|---|---|
| <img src="docs/assets/kubica.jpg" alt="Kubica in an ORLEN cap and black racing sunglasses" width="72" height="72"> | **Kubica** | Investigates current behavior, dependencies, and test coverage. |
| <img src="docs/assets/pudzian.jpg" alt="Pudzian squinting in the sun" width="72" height="72"> | **Pudzian** | Implements authorized changes, runs tests and fixes accepted defects. |
| <img src="skills/husarz-development/assets/report/kopernik.jpg" alt="Painted portrait of Kopernik" width="72" height="72"> | **Kopernik** | Reviews changes against acceptance criteria and verifies fixes. |
| <img src="skills/husarz-development/assets/report/malysz.jpg" alt="Małysz in a Red Bull helmet with skis over his shoulder" width="72" height="72"> | **Małysz** | Independently reviews the same changes and fixes, focusing on regressions, failure paths, and gaps in test coverage. |

The agents keep these names in every language.

## Development workflow

| Stage | What happens |
|---|---|
| 1. Requirements | Establish the goal, constraints, and acceptance criteria. Create the local task journal. |
| 2. Repository analysis | Inspect existing behavior, dependencies, and tests. |
| 3. Planning | Map requirements to proposed changes and checks. |
| 4. Risk assessment | Identify failure consequences and choices that need a user decision. |
| 5. Approval | Present the full plan in chat and wait for approval of that version. |
| 6. Implementation | Pudzian makes the approved changes and applies `$clean-code-separations` before testing, including after corrections. |
| 7. Testing | Pudzian builds the project, writes and runs tests within the approved scope, and checks startup where applicable. Husarz checks the tested changes against the saved rules before requesting approval. |
| 8. Independent review | Kopernik and Małysz independently check the same snapshot in parallel. Husarz reconciles their findings against code and tests. |
| 9. Fixes | Pudzian fixes defects, reruns tests, and repeats applicable startup checks when a fix can affect startup. Both reviewers verify the fixes. |
| 10. Completion | Format changed code, excluding Markdown. If formatting changes code, rebuild, rerun checks, and have both reviewers verify the result. |

The default startup rule requires the plan to identify a startup command and an existing readiness signal for the affected application. After the build and tests, Pudzian checks a fresh local or test instance before review. The check looks for expected visible content, such as a Swagger UI operation or a dashboard panel, or an app-specific signal such as a readiness endpoint for an application without a UI. Reviewers receive the startup command, the check attempted, and the result, including any prerequisite that prevented verification.

Before requesting approval in Development, Husarz checks the tested snapshot against every rule saved with the approved plan. The journal records the evidence for each rule. Violations return to implementation. Missing evidence requires further verification. Once all applicable rules pass, Husarz lists the changed files and summarizes the results. The user can request corrections or explicitly approve the tested snapshot and agree to start both reviews. Corrections return to implementation and testing before Husarz asks for approval again. Husarz reserves the first round only after confirming approval for the current snapshot.

Development and Review (with fixes) allow three automatic review rounds, including checks after fixes or formatting. If findings or required checks remain open after the third round, Husarz pauses. The user can authorize one extra round, revise the scope, or close the task with documented limitations.

## Models and reasoning effort

The [shared model rules](skills/husarz-development/references/common.md#models-and-delegation) apply to all workflows. The user selects the lead model in Codex. Routine assignments start with the lead's model and effort on GPT-6.3 Astra or GPT-6.2 Sol, up to `high`. Otherwise they start with GPT-6.2 Sol at `medium`.

| Stages and role | Model selection |
|---|---|
| 1, 3–5, 8–10 · Husarz | Sol at `medium` for routine planning and coordination. Astra at `medium` for complex planning or `high` for difficult, high-risk decisions. |
| 2 · Kubica | Routine settings for analysis. GPT-6 Luna at `high` for narrow lookups. Astra at `medium` for cross-service tracing or `high` for complex interactions. |
| 6–7, 9–10 · Pudzian | Routine settings for implementation, tests and fixes. Sol at `low` for mechanical edits and formatting or `high` for compatibility and multiple failure paths. Astra at `high` for difficult or high-risk changes. |
| 8–10 · Kopernik | Astra at `medium` for routine reviews or `high` for complex logic, user-visible behavior, API contracts or writes. Sol at `low` for purely mechanical edits. |
| 8–10 · Małysz | Sol at `high` for regression and coverage checks, including follow-up rounds. An unavailable Sol configuration blocks this review. |

Husarz reserves `xhigh` for exceptionally difficult questions with serious consequences. The assignment uses Astra, or Sol for Małysz. The journal records the reason. The same selection rules apply to follow-up checks.

## Saving and resuming tasks

Husarz uses an ignored `.husarz/tasks/` directory in the project checkout when available. The task directory name combines the local start date with a short English description.

```text
.husarz/tasks/30-11-2026-order-export/
├── progress.md
├── plan-v1.md
├── rules-v1.md
├── report.html
└── report-version.js
```

The [journal](skills/husarz-development/assets/progress.md) records the entry skill, decisions, results and next action. Each Development [plan version](skills/husarz-development/assets/plan.md) has a matching rules file. Husarz Fix, direct reviews and Clean code save the applicable rules without a plan. Development adds `/.husarz/` to the root `.gitignore` on the first writable run. For checkouts without task record exclusions, Husarz Fix, direct reviews and Clean code use a private location outside worktrees and show the absolute path in chat.

### Handoff to a new chat

When the lead agent's context usage exceeds **60%** and work remains, Husarz saves a checkpoint. With user authorization and client support, it continues in a new chat in the same checkout. Plan approval and pending questions carry over. A standing instruction in `~/.codex/AGENTS.md` can authorize every handoff. [Handoff procedure](skills/husarz-development/references/context-handoff.md)

### Resuming an interrupted task

Start a new chat in the same checkout with the original skill and name the task directory. For external records, use the absolute path from the previous chat.

```text
$husarz-development Resume task 30-11-2026-order-export.
```

Husarz checks the working files against the journal, repeats missing or outdated checks, and restores the recorded mode and decisions. Older journals without a mode resume as Development.

## Local task report

For Development and both Review skills, Husarz opens `report.html` in the default browser when possible and links it in chat at startup and on resume. The offline report shows task progress, plan history, decisions, accepted risks, and review findings. It refreshes when a checkpoint changes the report. [Report format and manual updates](skills/husarz-development/references/report.md)

![CSV export task during fixes, showing the approved plan, review findings, decisions, and accepted risks](docs/assets/example-task-report.png)

## User decisions

During Development planning, the user chooses the full set of unit test changes the task normally requires, essential changes only, or no unit test changes. The plan records that choice. Husarz Fix, Review (with fixes) and Clean code use the full relevant unit test scope by default, subject to user limits. Clean code includes proposed test changes in the cleanup approval. Relevant existing tests still run during verification.

When a plan changes the architecture, Husarz shows the affected components and their interactions before approval. A text diagram or labeled illustration appears in the plan file, chat, and report.

Choices affecting scope, product behavior, acceptance criteria, or accepted risk are resolved before plan approval. This includes new obligations such as maintaining a dependency fork or publishing another package. If a choice arises during implementation or corrections, the affected work pauses until the user answers.

Questions at every stage use the client's input form when available, with chat as a fallback. For multiple-choice questions, users can select an option or enter their own answer.

Plan mode availability depends on the Codex client. If the user controls mode selection, they can enable Plan mode before requirements analysis. When the mode restricts writes, files and reports are updated once editing is available again.

## Skills and tools

The repository includes five entry skills, four supporting skills, subagent profiles, and reporting scripts. RTK and Caveman are optional.

| Purpose | Skill or tool |
|---|---|
| Select test scenarios | `$test-case-designer` when requested or when scenario selection is unclear, according to the project rules |
| Implement changes and write tests | Pudzian uses the saved rules for the affected language and project |
| Verify changed unit tests | `$verify-simplify-unit-tests` applies the same approved rules through fixes and rechecks |
| Format changed code before Development testing and at final cleanup | `$clean-code-separations` |
| Write or review technical documentation | [`$simple-documentation`](#writing-documentation) |
| Keep code changes focused | [Built-in clean code rules](skills/husarz-development/references/clean-code-rules.md) |
| Communication style | `$caveman` according to user preferences |
| Compact command output | RTK according to the local `RTK.md` |

## Versioning

Each bundled skill has its own `metadata.version` and `CHANGELOG.md`. Pending changes go under `Unreleased`. Releases increment PATCH for compatible fixes, MINOR for compatible extensions, and MAJOR for incompatible changes to behavior or the resume format. Plan numbers are local to each task and independent of skill versions. [Skill definition](skills/husarz-development/SKILL.md) · [Husarz changelog](CHANGELOG.md)
