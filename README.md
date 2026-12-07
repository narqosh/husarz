![Husarz — a winged rider and red lance framed by feathers and armor](docs/assets/husarz-banner.svg)

# Husarz

Husarz coordinates development tasks in Codex from requirements through verification. The lead agent presents a plan for approval, delegates implementation and testing, and coordinates two independent reviews. It records progress in the project's local checkout.

## Installation

Husarz runs in Codex on **Windows and macOS**. A per-user installation requires Git, Python 3.9 or later, and a Codex client with skill and subagent support. Clone the repository into a directory that will remain on the computer.

The installer places four skills in `~/.agents/skills` and four profiles in the Codex user's `agents` directory (normally `~/.codex/agents`). If `CODEX_HOME` is set, the installer uses its `agents` subdirectory. Windows supports installation without WSL, Developer Mode, or administrator privileges.

RTK, Ponytail, and Caveman are optional. The installer lists missing add-ons and links to their repositories.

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

## First task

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

Repository rules define how code, tests, and documentation should be written and reviewed. [Global rules](skills/husarz-development/references/global-rules.md) apply across languages. [.NET rules](skills/husarz-development/references/dotnet-rules.md) add conventions for .NET work.

Husarz creates `.husarz/rule-overrides.md` for project-specific changes. Use an existing rule ID to change its instruction, set it to `off` to disable it, or add a new ID for a team convention. For example, a project that uses NUnit can override the default test framework with one line.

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
| <img src="docs/assets/pudzian.jpg" alt="Pudzian squinting in the sun" width="72" height="72"> | **Pudzian** | Implements the approved plan, runs tests, and fixes reported defects. |
| <img src="skills/husarz-development/assets/report/kopernik.jpg" alt="Painted portrait of Kopernik" width="72" height="72"> | **Kopernik** | Reviews changes against acceptance criteria and verifies fixes. |
| <img src="skills/husarz-development/assets/report/malysz.jpg" alt="Małysz in a Red Bull helmet with skis over his shoulder" width="72" height="72"> | **Małysz** | Independently reviews the same changes and fixes, focusing on regressions, failure paths, and gaps in test coverage. |

The agents keep these names in every language.

## Task workflow

| Stage | What happens |
|---|---|
| 1. Requirements | Establish the goal, constraints, and acceptance criteria. Create the local task journal. |
| 2. Repository analysis | Inspect existing behavior, dependencies, and tests. |
| 3. Planning | Map requirements to proposed changes and checks. |
| 4. Risk assessment | Identify failure consequences and choices that need a user decision. |
| 5. Approval | Present the full plan in chat and wait for approval of that version. |
| 6. Implementation | Pudzian makes the approved changes. |
| 7. Testing | Pudzian builds the project, writes and runs tests within the approved scope, and checks startup where applicable. |
| 8. Independent review | Kopernik and Małysz independently check the same snapshot in parallel. Husarz reconciles their findings against code and tests. |
| 9. Fixes | Pudzian fixes defects, reruns tests, and repeats applicable startup checks when a fix can affect startup. Both reviewers verify the fixes. |
| 10. Completion | Format changed code, excluding Markdown. If formatting changes code, rebuild, rerun checks, and have both reviewers verify the result. |

The default startup rule requires the plan to identify a startup command and an existing readiness signal for the affected application. After the build and tests, Pudzian checks a fresh local or test instance before review. The check looks for expected visible content, such as a Swagger UI operation or a dashboard panel, or an app-specific signal such as a readiness endpoint for an application without a UI. Reviewers receive the startup command, the check attempted, and the result, including any prerequisite that prevented verification.

Each task allows three automatic review rounds, including checks after fixes or formatting. If findings or required checks remain open after the third round, Husarz pauses. The user can authorize one extra round, revise the scope, or close the task with documented limitations.

## Models and reasoning effort

| Task | Model selection |
|---|---|
| Leadership, planning, and risk assessment | Astra 6.2 at `medium` by default. |
| Repository analysis | Usually Sol 6.2 at `medium`. Use Luna 6 at `low` for a narrow lookup and Astra 6.2 at `medium` for cross-service analysis. |
| Implementation and testing | Sol 6.2 at `medium` for local refactoring and routine changes, `high` for well-defined changes involving older data or several failure paths, and `low` for mechanical edits. |
| Kopernik's review | Astra 6.2 at `medium` for routine changes or `high` for user-visible behavior, API contracts, or writes. Sol 6.2 at `low` for mechanical edits. |
| Małysz's review | Sol 6.2 at `xhigh` for every round, including verification of fixes. If this configuration is unavailable, Małysz's review is blocked. |

For roles other than Małysz, Astra 6.2 at `high` is appropriate for complex logic or serious failure consequences. Reserve `xhigh` for an exceptionally difficult question where a mistake would have serious consequences, such as concurrent payment retries after a partial write. Record the reason for the selection in the journal.

## Saving and resuming tasks

Husarz saves each task under `.husarz/tasks/` in the project checkout. The directory name combines the local start date with a short English description.

```text
.husarz/tasks/30-11-2026-order-export/
├── progress.md
├── plan-v1.md
├── rules-v1.md
├── report.html
└── report-version.js
```

The [journal](skills/husarz-development/assets/progress.md) records decisions, results, and the next action. Each [plan version](skills/husarz-development/assets/plan.md) has a matching rules file. On the first writable run, Husarz adds `/.husarz/` to the root `.gitignore`. Previously tracked files stay tracked.

### Handoff to a new chat

When the lead agent's context usage exceeds **60%** and work remains, Husarz saves a checkpoint. With user authorization and client support, it continues in a new chat in the same checkout. Plan approval and pending questions carry over. A standing instruction in `~/.codex/AGENTS.md` can authorize every handoff. [Handoff procedure](skills/husarz-development/references/context-handoff.md)

### Resuming an interrupted task

Start a new chat in the same checkout and name the task directory.

```text
$husarz-development Resume task 30-11-2026-order-export.
```

Husarz checks the working files against the journal, repeats missing or outdated checks, and resumes the latest plan.

## Local task report

Husarz opens `report.html` in the default browser when possible and links it in chat at startup and on resume. The offline report shows task progress, plan history, decisions, accepted risks, and review findings. It refreshes when a checkpoint changes the report. [Report format and manual updates](skills/husarz-development/references/report.md)

![CSV export task during fixes, showing the approved plan, review findings, decisions, and accepted risks](docs/assets/example-task-report.png)

## User decisions

During planning, the user chooses the full set of unit test changes the task normally requires, essential changes only, or no unit test changes. The plan records that choice. Relevant existing tests still run during verification.

When a plan changes the architecture, Husarz shows the affected components and their interactions before approval. A text diagram or labeled illustration appears in the plan file, chat, and report.

Choices affecting scope, product behavior, acceptance criteria, or accepted risk are resolved before plan approval. This includes new obligations such as maintaining a dependency fork or publishing another package. If a choice arises during implementation or review, the affected work pauses until the user answers.

Questions at every stage use the client's input form when available, with chat as a fallback. For multiple-choice questions, users can select an option or enter their own answer.

Plan mode availability depends on the Codex client. If the user controls mode selection, they can enable Plan mode before requirements analysis. When the mode restricts writes, files and reports are updated once editing is available again.

## Skills and tools

The repository includes `husarz-development`, three supporting skills, subagent profiles, and reporting scripts. RTK, Ponytail, and Caveman are optional.

| Purpose | Skill or tool |
|---|---|
| Select test scenarios | `$test-case-designer` when requested or when scenario selection is unclear, according to the project rules |
| Implement changes and write tests | Pudzian uses the approved rules for the affected language and project |
| Verify changed unit tests | `$verify-simplify-unit-tests` applies the same approved rules through fixes and rechecks |
| Format changed code before completion | `$clean-code-separations` |
| Keep code changes focused | `$ponytail` in `full` mode |
| Communication style | `$caveman` according to user preferences |
| Compact command output | RTK according to the local `RTK.md` |

## Versioning

Each bundled skill has its own `metadata.version` and `CHANGELOG.md`. Pending changes go under `Unreleased`. Releases increment PATCH for compatible fixes, MINOR for compatible extensions, and MAJOR for incompatible changes to behavior or the resume format. Plan numbers are local to each task and independent of skill versions. [Skill definition](skills/husarz-development/SKILL.md) · [Husarz changelog](CHANGELOG.md)
