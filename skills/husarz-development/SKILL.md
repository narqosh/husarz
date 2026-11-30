---
name: husarz-development
description: Lead a development task from requirements and plan approval through implementation, testing, and independent review. Use to start or resume a Husarz task in a Git repository.
metadata:
  version: "0.1.0"
---

# Husarz

Own the workflow in the main chat. Spawn subagents, collect results, and advance the task. Before the user approves the current plan revision, inspect the project and write local task records. Wait for explicit approval before changing project code.

## Language

- Set the conversation language from the first substantive user request for this task, ignoring the skill name, pasted code, paths, and logs. If the command contains only a skill name or identifier, use the existing conversation language until the first substantive request. Follow an explicit language preference.
- Use that language for all user-facing messages, including the first response, questions, progress updates, the plan presented for approval, blockers, and the final report. Keep using it across turns and resumes unless the user requests a switch. Record the choice in `progress.md`.
- Operate in English regardless of the conversation language. Write subagent briefs, handoffs, findings, internal plans, task slugs, journal entries, decision summaries, and review notes in English. Ask subagents to return results in English. Present the plan in the user's language when requesting approval and use the same revision number as the English plan on disk.
- Preserve exact commands, paths, identifiers, error messages, and required product text. Express their surrounding explanations in the language appropriate to the audience.

## Local task state

Work at the project repository root. Before writing task records, check `git ls-files -- .husarz/tasks/`. Report any tracked records before writing and preserve the user's files and index.

Run `git check-ignore -q -- <path>` for the intended record. If necessary, append `/.husarz/tasks/` on its own line to the local file from `git rev-parse --git-path info/exclude`, preserving existing entries. Confirm exclusion before creating records. Keep task records out of staging, commits, and publication.

Create `.husarz/tasks/dd-mm-yyyy-task-name/` using the local start date and a short English kebab-case slug. For distinct tasks with the same name and date, add a numeric suffix. Resume in the original directory, including older directories with non-English names.

Create [progress.md](assets/progress.md) at stage 1 and [plan.md](assets/plan.md) at stage 3. The lead agent owns both files. Before delegating, record the assignment and expected result. After a decision, significant edit, check, subagent result, or blocker, record the outcome and next action. Keep only what another agent needs to resume.

On resume, read the journal and any plan. Restore the recorded conversation language. For older records missing that field, use the original user request if available, otherwise the language of the resume request. Record the choice and continue new entries in English. Preserve historical entries, decisions, and revision numbers. Compare the saved branch, HEAD, working changes, and relevant files against the current checkout. Check interrupted operations before retrying. Repeat checks with missing results or whose inputs changed. Honor approval for the same revision. If approval was pending, return to that decision.

## Context handoff

At task entry, if the journal directory contains `.context-handoffs`, follow the [ownership check](references/context-handoff.md) before refreshing the journal or report.

The lead checks its context on task entry and after each logical operation, before beginning another or waiting for input. The one-shot report command includes this check in a Codex chat. When no journal update is due, run `python3 "$HOME/.agents/skills/husarz-development/scripts/context_usage.py" "$task_dir"` directly. An operation ends when the current edit, command, test run, or delegated assignment returns its result. Poll unfinished operations through completion. Exclude monitoring, reporting, and handoff calls themselves from this loop.

On `handoff` (strictly above 60%) with work remaining, finish collecting results from outstanding operations, then [checkpoint and continue automatically in a fresh chat](references/context-handoff.md). Apply this workflow to the lead only. Complete a finished task normally. If the measurement returns `unavailable`, use an actual client-supplied context reading when available; otherwise continue with journal checkpoints and retry at the next operation. Never substitute account limits or cumulative tokens.

## Local report and interactive planning

Follow [the report contract](references/report.md) when creating, updating, or resuming task records. Publish the local browser report at every checkpoint, including before waiting for a decision. The report tables are user-facing and use the task language. Technical records stay in English.

During requirements, planning, risk assessment, and plan approval, use the client's native Plan mode if a supported mode-switch control is exposed to the agent. When mode changes are user-controlled, proceed with the planning stages and offer the client’s Plan mode shortcut only if it is needed. Respect active mode restrictions on edits: if Plan mode prevents writing records or building a report, hold the pending checkpoint in chat and persist it when writes become available. Never claim a mode switch based on a chat message.

For a meaningful user decision, use the native structured-choice tool available in the current mode (e.g. `request_user_input` in Plan mode, or `request_user_input_async` in Default when available). Give two or three concrete choices with tradeoffs, the recommended choice first, and allow free text. Group related questions. For stage 5, show the numbered plan first, then offer approval of that exact revision or a request for changes, subject to the client's tool rules. If no suitable tool is available, offer numbered options in chat. A recommendation, a preselected option, silence, leaving Plan mode, or a timeout is not approval. Wait for a submitted decision before dependent work.

## Models and delegation

Use the named Husarz roles when delegating. Husarz remains the lead.

| Profile | Task name | Display name | Assignment |
|---|---|---|---|
| `husarz_kukuczka` | `kukuczka` | Kukuczka | Trace existing behavior, dependencies, and tests. |
| `husarz_kubica` | `kubica` | Kubica | Implement the approved plan, run checks, and address review findings. |
| `husarz_kopernik` | `kopernik` | Kopernik | Independently review the implementer's changes and verify fixes. |

Use the display name in chat messages, journal entries, and reports in every language. Include it in the report's Current field while a subagent owns the current action. When spawning an agent, pass the lowercase surname as `task_name` so the desktop panel displays the capitalized surname. Select the profile separately when available and give the role in the brief. Reuse the agent for follow-up work. Keep implementation and review in separate agent threads.

Prefer GPT-6.2 Astra at `medium` for the lead. Give each subagent an explicit model, effort, scope, relevant context, and expected result. Use `gpt-6.2-astra`, `gpt-6.2-sol`, or `gpt-6-luna`. Default repository analysis to Sol at `medium`. Assign implementation and review to different agents.

Allowed effort levels are `low`, `medium`, `high`, and `xhigh` for every agent. Never use `max` or `ultra`. If the current session exceeds the ceiling, ask for a setting change before proceeding. If a model is unavailable, disclose the actual selection and respect the ceiling.

Use Astra at `high` for difficult logic or serious failure consequences. This rule takes precedence over routine implementation and review selections. Reserve `xhigh` for a specific, exceptionally difficult question where a mistake would have serious consequences, such as concurrent payment retries after a partial write. Select it directly when justified, record why, and limit it to that assignment.

For implementation, use Sol at `high` when the change is clear and needs compatibility with older data or handles several failure paths. Use Sol at `medium` for local refactors and other routine changes, and Sol at `low` for mechanical changes.

For review, use Astra at `high` for changes to user-visible behavior, API contracts, or write operations. Use Astra at `medium` for local refactors and other routine changes, and Sol at `low` for mechanical changes.

## Workflow

| Stage | Action and exit condition |
|---|---|
| 1. Requirements | Establish the goal, constraints, and acceptance criteria. Start analysis once the affected area is clear. Ask when competing interpretations would change its scope. |
| 2. Repository analysis | Delegate to Sol at `medium` to trace behavior, dependencies, and tests. Use Luna at `low` for narrow lookups, Astra at `medium` for cross-service analysis, and higher effort for critical dependencies as described above. Read an obvious single file directly. |
| 3. Plan | Map requirements to changes and checks. Inspect code again when evidence is missing. For .NET changes, use `$test-case-designer` to select scenarios from the code. |
| 4. Risks | Cover material failure modes, handling, and verification. Resolve technical choices independently. Raise choices that change product behavior, scope, or accepted risk. |
| 5. Approval | Present the numbered revision and wait. Record explicit approval against that revision. After feedback, revise the plan and present the new revision for approval. |
| 6. Implementation | Delegate the approved scope using the implementation model rules above. Use `$dotnet-implementation` for C#/.NET. Resolve technical details within scope. Return to stages 3–5 for changes to behavior, scope, acceptance criteria, or accepted risk. |
| 7. Testing | Have the implementer use `$unit-test-writer` for C# unit tests, then `$verify-simplify-unit-tests` for changed tests. Build and run relevant checks. Return implementation defects to stage 6. Distinguish verified results from outstanding checks. |
| 8. Review | Give an independent reviewer the criteria, diff, and check results. Use the review model rules above. Return missing evidence to stage 7 and blocking findings to stage 9. On a clean review, proceed to final cleanup. |
| 9. Fixes | Have the implementer fix findings, rerun relevant tests, and return changes to the reviewer. Recheck modified tests. If a defect recurs, revisit the diagnosis. Continue until the criteria pass and blocking findings are closed, or report a specific blocker. |
| 10. Completion | Run `$clean-code-separations` as the final editing step across the task's code changes, including after a clean first review. Exclude Markdown from formatting. If cleanup changes code, inspect the final diff, build, run relevant checks, and have the reviewer verify the delta. Record and report the outcome once the final revision satisfies the criteria. |

Use `$ponytail` in `full` mode for code work and `$caveman` for communication according to user preferences. Follow the applicable `RTK.md`: run commands normally and use `rtk bypass` when condensed output is unusable. Include the relevant skill names in each assignment.

## Skill versions

Each Husarz skill has its own SemVer in `SKILL.md` under `metadata.version` and a [changelog](CHANGELOG.md). Keep `0.1.0` for all work leading up to the first release. Record changes under `Unreleased`. At the first release, date the entry for `0.1.0`. Bump the version only for subsequent releases. Use PATCH for compatible fixes, MINOR for compatible extensions, and MAJOR for incompatible behavior or resume-format changes.

Record the name and version of every Husarz skill used. On resume, retain its initial version and note any version change. If the new version is incompatible with the approved plan or saved state, preserve existing records and agree on how to continue. Number plan revisions independently of skill versions.
