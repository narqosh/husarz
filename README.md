![Husarz — a winged rider and red lance framed by feathers and armor](docs/assets/husarz-banner.svg)

# Husarz

Husarz coordinates development tasks in Codex from requirements through verification. The lead agent presents a plan for approval, delegates implementation and testing, and coordinates two independent reviews. It records progress in the project's local checkout.

## Installation, updates, and removal

Husarz runs in Codex on **Windows and macOS**. A per-user installation requires Git, Python 3.9 or later, and a Codex client with skill and subagent support. Clone the repository into a directory that will remain on the computer.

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

The installer places four skills in `~/.agents/skills` and four profiles in the Codex user's `agents` directory (normally `~/.codex/agents`). If `CODEX_HOME` is set, the installer uses its `agents` subdirectory. Windows supports installation without WSL, Developer Mode, or administrator privileges.

### Optional add-ons

Husarz can run on its own. During installation, it checks locally for RTK, Ponytail, and Caveman. For each missing add-on, the installer displays a recommendation and a repository link for manual installation. Installation finishes automatically when all add-ons are present or when running without an interactive terminal.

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

## First task

After installation, start a new Codex chat in the project repository. For example, to export orders, enter the following request.

```text
$husarz-development Add a CSV export for orders. Apply the active filters and preserve the table's column order.
```

After inspecting the current behavior, Husarz presents the full `Plan v1` in chat. The plan opens with a short summary (TL;DR). It lists user requirements, repository findings with sources, and assumptions that can be corrected. It also covers implementation steps, checks, acceptance criteria, and risks.

Explicit approval of the current version, such as **“Approve Plan v1”**, authorizes implementation. If feedback changes the first plan, Husarz presents `Plan v2` for approval. Later changes to agreed behavior, scope, acceptance criteria, accepted risk, or maintenance obligations also require a new approval.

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
| 5. Approval | Present the complete plan in chat. Implementation requires explicit approval of that version. |
| 6. Implementation | Pudzian makes the approved changes. |
| 7. Testing | Pudzian writes the necessary tests, builds the project, runs relevant checks, and identifies anything still unverified. |
| 8. Independent review | Kopernik and Małysz review the same snapshot in parallel against the same criteria. Husarz compares their findings, merges duplicates, resolves disagreements using code or tests, and records the authors and rationale for each finding. |
| 9. Fixes | When fixes are needed, Pudzian applies them and reruns the tests. Both reviewers verify the changes in parallel. |
| 10. Completion | Format changed code, excluding Markdown. If formatting changes code, rebuild, repeat the relevant checks, and have both reviewers verify the final changes. |

A task allows up to three automatic review rounds: the initial review and two follow-up checks. One round covers Kopernik and Małysz reviewing the same snapshot. The journal records it before dispatch. Recovering a missing response for that snapshot uses the same round. The count carries over on resume, after plan revisions, and through final formatting. If the third round leaves findings or required verification open, Husarz pauses before further fixes and presents the remaining items. The user can authorize one extra round, revise scope, or close with documented limitations. Only explicit authorization extends the allowance.

For .NET changes, both reviewers check whether the project's EF Core provider can translate a LINQ equivalent for each new or changed raw SQL query. For status-based metrics, they also verify explicit, named status lists in C# and database-side aggregation.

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

Each task has a directory inside the project. Its name contains the local start date and a short English description. A task with two plan versions has the following files.

```text
.husarz/tasks/30-11-2026-order-export/
├── progress.md
├── plan-v1.md
├── rules-v1.md
├── plan-v2.md
├── rules-v2.md
├── report.html
└── report-version.js
```

- **`progress.md`** starts at the requirements stage. It records the current stage, repository state, skill version, decisions, results, and next action. [Journal template](skills/husarz-development/assets/progress.md)
- **`plan-vN.md`** contains one numbered plan, its approval status, and the full text presented to the user. Each new version gets a separate file. Older tasks can still have a single `plan.md`. [Plan template](skills/husarz-development/assets/plan.md)
- **`rules-vN.md`** records the applicable rules and expected evidence in English. The matching plan links to this file in the task language. Pudzian and both reviewers use the approved version through fixes and task resumes.

On the first writable run, Husarz adds `/.husarz/` to the repository's root `.gitignore`, creating the file if needed. This covers both task records and local rule overrides. Files already tracked by Git stay tracked.

### Handoff to a new chat

Husarz checks the lead agent's context usage at task entry and after completed operations such as edits and tests. A one-shot report build in a chat with `CODEX_THREAD_ID` set includes this check. Handoff starts when usage is **above 60%** of the context window. The first check uses the latest available measurement. Subsequent checks also detect threshold crossings between checks, including across context compaction.

If work remains after a threshold crossing, Husarz collects outstanding results, saves a checkpoint in `progress.md`, and resumes in a new chat in the same checkout. A standing user instruction in `~/.codex/AGENTS.md` can request this for every Husarz task and each subsequent handoff without repeated confirmation. A request in the task itself can also cover that task. If the client cannot create the chat or lacks the required authorization, work continues in the current chat.

The destination chat resumes from the checkpoint. Previous plan approval remains valid and pending questions stay open. If context usage cannot be measured, work continues in the current chat and the next operation triggers another check. [Handoff procedure](skills/husarz-development/references/context-handoff.md)

### Resuming an interrupted task

Start a new chat in the same checkout and give it the existing task directory name.

```text
$husarz-development Resume task 30-11-2026-order-export.
```

If a handoff has started, Husarz checks which chat owns the task. It compares the saved journal with the current branch, revision, and working files. It repeats checks whose results are missing or whose inputs have changed. It resumes the highest numbered plan and presents it again if approval is pending. Translating an older plan or adapting its format preserves its number and recorded approval.

## Local task report

The example below shows a CSV export task during the fixes stage.

![Husarz report for REPOSITORY-NAME showing the workflow, approved CSV export plan, review findings, decisions, and accepted risks](docs/assets/example-task-report.png)

At startup, Husarz saves the report and asks the default browser to open it. The chat includes a link to the local `report.html` even if the browser cannot open. Husarz shares the link again on resume.

The report shows the title, goal, time since the last public update, and the state of all ten stages. Reopening the report preserves the publication time. Plan history lists each saved version separately, oldest first, in numeric order. Each card shows its number and approval status and opens to its full public content, starting with the TL;DR for current-format plans. The latest plan opens by default. An older task with one surviving plan shows that version.

Decisions and changes of scope or plan share one chronological list. Blue cards show decisions and purple cards show changes. Each entry and explicitly accepted risk identifies its stage. The review section appears from the start. Findings are sorted by priority and show their status and outcome, such as a verified fix or the reason for skipping one. Each attributed finding shows the corresponding reviewer's portrait, or both portraits for a shared finding.

Husarz runs the generator at each checkpoint. A visible browser tab checks the local `report-version.js` about every 2.5 seconds and reloads when a new version appears. Keep `report.html`, `report-version.js`, all linked rules files, and any PNG illustrations referenced by plans in the same directory. The report works offline without a server. When resuming an older task, missing report tables are populated from journal evidence. [Report format](skills/husarz-development/references/report.md)

For continuous reporting while editing the journal or plans manually, run the following command from the project root, substituting the task directory name.

```sh
python3 "$HOME/.agents/skills/husarz-development/scripts/report.py" --watch ".husarz/tasks/dd-mm-yyyy-task-name"
```

In PowerShell, use `py -3` or a `python` command that runs Python 3.9 or later.

## User decisions

During planning, the user chooses the full set of unit test changes the task normally requires, essential changes only, or no unit test changes. The plan records that choice. Relevant existing tests still run during verification.

When a plan changes the architecture, Husarz shows the affected components and their interactions before approval. A text diagram or labeled illustration appears in the plan file, chat, and report.

Choices affecting scope, product behavior, acceptance criteria, or accepted risk are resolved before plan approval. This includes new obligations such as maintaining a dependency fork or publishing another package. If a choice arises during implementation or review, the affected work pauses until the user answers.

Questions at every stage use the client's input form when available, with chat as a fallback. For multiple-choice questions, users can select an option or enter their own answer. Before asking for approval, Husarz presents the complete plan version in chat. The user can approve it or request changes. The question stays open until answered.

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
