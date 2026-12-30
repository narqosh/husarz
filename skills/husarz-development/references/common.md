# Shared Husarz instructions

The lead owns the task in the main chat. Use the entry skill's workflow and edit permissions. On resume the recorded mode takes precedence. Resolve links from the file containing them. These instructions and helpers ship with `husarz-development`.

## Language

- Set the conversation language from the first substantive user request for this task, ignoring the skill name, pasted code, paths, and logs. If the command contains only a skill name or identifier, use the existing conversation language until the first substantive request. Follow an explicit language preference.
- Use that language for all user-facing messages, including the first response, questions, progress updates, the canonical plan, blockers, and the final report. Use it for plan headings and content in the file, chat, and browser report. Keep using it across turns and resumes unless the user requests a switch. Record the choice in `progress.md`.
- Operate in English regardless of the conversation language. Write subagent briefs, handoffs, internal findings, task slugs, technical journal entries, internal decision summaries, and review notes in English. Ask subagents to return results in English.
- Preserve exact commands, paths, identifiers, error messages, and required product text. Express their surrounding explanations in the language appropriate to the audience.

## Running the local helpers

Use the installed Python 3.9+ interpreter. The examples below and in the references use `python3` on macOS. In Windows PowerShell, use `py -3` (or `python` if that is the installed Python 3 command). Set `$task_dir` to the absolute task directory and `$scripts` to `"$HOME/.agents/skills/husarz-development/scripts"`. Quote paths on both platforms. Write task records in UTF-8.

## Local task state

Work at the project repository root. Use `.husarz/tasks/` for in-checkout records. Before writing there, check `git --no-optional-locks ls-files -- .husarz/tasks/` and `git --no-optional-locks check-ignore -q -- <intended-record>`. Report any tracked records and preserve the user's files and index. Use an ignored path for new in-checkout records.

For a new task, determine the scope and run the project rules helper before creating records. Development uses the writable helper when permitted. It adds `/.husarz/` to the root `.gitignore` before creating project files. All other modes use the [private record location rules](existing-changes.md#start-and-resume). Keep task records out of staging, commits, and publication.

Name the task directory `dd-mm-yyyy-task-name` using the local start date and a short English kebab-case slug. For distinct tasks with the same name and date, add a numeric suffix. Set `$task_dir` to the absolute path and share it in chat. Preserve the path on handoff and resume, including for external records and older directories with non-English names.

Create [progress.md](../assets/progress.md) at the entry stage. Set `Task mode` to the invoking skill name. Run `git --no-optional-locks rev-parse --show-toplevel`, resolve the result to its canonical absolute filesystem path, and save it as `Checkout path`. The lead owns the journal, plans, and their versioned rule files. Before delegating, record the assignment and expected result. After a decision, significant edit, check, subagent result, or blocker, record the outcome and next action. Keep only what another agent needs to resume. Save the exact scope, rule source, snapshot and outstanding question or decision before waiting. For decisions requiring approval, only explicit consent authorizes the presented work. Recheck its scope and inputs before applying it.

On resume, read the journal and resolve the current checkout root using the same Git command. Verify that it matches `Checkout path` before any writes, including ownership, report and context checks, before dispatch, and before using saved approvals. For a mode-less Development journal from 1.2.0 or earlier, the resolved location under the current checkout's `.husarz/tasks/` identifies the checkout when the field is absent. Otherwise, a missing or mismatched path blocks continuation until the original checkout is established from task evidence.

After confirming the checkout, check ownership. Restore the recorded mode and read its skill. Never infer permission to edit from a different resume command. Journals from Development releases through 1.2.0 have no mode and resume as Development. Restore the recorded conversation language. For older records missing that field, use the original user request if available, otherwise the language of the resume request. Record the choice and continue new technical entries in English. Preserve historical entries, decisions, and plan numbers. Compare the saved branch, HEAD, working changes, and relevant files against the current checkout. Check interrupted operations before retrying. Repeat checks with missing results or whose inputs changed. Restore the recorded rules and pending decisions before continuing. Follow the entry skill's resume instructions.

## Project rules

For a new task, run `python3 "$scripts/rules.py" .` at the project root before assigning analysis. On Windows use the Python launcher described above. Include `--read-only` outside Development, during Plan mode or whenever project writes are restricted. It reads existing overrides and uses shipped defaults when the file is absent. For Development only, on the first writable checkpoint, run the command without `--read-only` to create the starter if missing. An approved plan keeps its recorded rules.

Use the [global rules](global-rules.md) for all tasks. For code work in every mode, include the applicable [clean code rules](clean-code-rules.md) from the same output. Add `--dotnet` when the affected work involves .NET, including the .NET portion of a mixed task. If discovery reveals .NET work, rerun with the flag before freezing rules, retaining any required `--read-only` flag. When the helper reports creating `.husarz/rule-overrides.md`, link to it in the task update. An override keeps the scope of its built-in ID. A project entry replaces the same ID, adds a new ID, or disables an existing ID with `off`. Report configuration errors and resolve them before using the rules.

Apply project-defined rules wherever their stated scope fits. Select rules for the affected work, including applicable analysis, implementation, testing and documentation instructions. For EF Core data access changes, include `EF-DBCONTEXT` when enabled. Give the analyst relevant rules during discovery.

Save the selected IDs and full operative text atomically in the task directory. Write the rules file in English. When translating a project override, preserve all conditions and exceptions and keep identifiers, commands, and required literal text verbatim. In the rules file, identify the expected evidence for any rule whose compliance depends on execution or an earlier decision. Examples include the migration command and result, a representative console log for a process, or the release used for a compatibility decision. If the selection is empty, state that in the rules file. Use the filename specified by the workflow. Keep the saved source immutable and recover it if missing before resuming.

In each assignment, give Pudzian or the assigned reviewer (Kopernik or Małysz) the path to those rules and require them to read it. Use the same source through implementation, tests, review rounds, fixes, and cleanup. Pudzian records the relevant evidence as work proceeds and includes it with the diff. Each reviewer cites each applicable rule ID and marks it `verified` with supporting evidence, `violated` with evidence of a breach, or `unverified` when evidence is missing or inconclusive, including for a claimed exception. For an unverified rule, name the missing evidence and the smallest check that could resolve it. For a qualitative judgment, cite the affected code and explain the impact.

### Legacy support decisions

Apply `GLOBAL-LEGACY-APPROVAL` in every Husarz mode before authorizing a plan, assigning edits, or writing code that adds or expands legacy support. This workflow checkpoint applies regardless of project rule overrides. A subagent that discovers a need for legacy support reports it to the lead and leaves that part untouched.

Use the [user question workflow](#user-questions-at-every-stage) to ask whether to include the specific support. Explain which inputs or consumers depend on it and what each choice means. In Development, resolve this choice before presenting the plan that includes it. If the need emerges after plan approval, pause the affected work and obtain a new decision before updating the plan. In other editing modes, resolve the choice before assigning or making the change.

Reuse the recorded answer to the dedicated legacy question when resuming the same scope. Ask again if the proposed support changes. Silence and general task, plan, or implementation approval leave the legacy decision pending. If the user declines, omit that support and continue independent work. Ask how to proceed if the decision conflicts with another requirement.

## Snapshot

Record the exact inputs to an approval or review. Identify the snapshot by commit for committed changes, or by base commit and a digest covering all reviewed changes, including new files, for a dirty checkout. Record the scope and how the digest was computed so the comparison can be repeated after an interruption. Include both index and working tree changes, paths and contents of new files and any unchanged files covered by an explicit scope.

## Clean code checks

Compare the code to each applicable saved rule. Look for misplaced models, mixed responsibilities, naming, dependencies, redundant logic, missing separations and formatting. Trace state changes through persistence and failure paths. Identify affected imports, project entries, registrations and tests. Respect project overrides and exclusions. Keep unrelated defects separate.

Apply the saved `GLOBAL-METHODS` rule to every new or changed method, including extracted helpers. Check the name against the implementation and its call sites. During review, report violations as required corrections and suggest a specific replacement.

When `GLOBAL-COMMENTS` applies, read the affected comments as a separate pass. Check what a reader would expect to happen, then trace the condition and result in code. Include tests and unchanged comments beside changed logic. In review, cite the location, the likely misunderstanding and a simpler wording. Respect the rule’s limits on editing existing text.

Apply the saved `GLOBAL-METHOD-LENGTH` rule to every changed method, function, UI component, test and extracted helper after formatting. Inspect the full body even when only a few lines changed. Check each exception against that rule. Treat class size and nesting thresholds as review prompts where applicable. Check test grouping against the saved `GLOBAL-TEST-CLASSES` rule when present. For proposed and implemented refactorings, check the saved `GLOBAL-REFACTORING` rule when applicable. Distinguish required corrections from preferences. Pass the saved rules to formatting and test skills so they respect overrides and disabled rules.

## Verification

For authorized edits in Husarz Fix, Review (with fixes) and Clean code, default to all relevant unit test changes required by the saved rules. Respect any user limits and record the selected scope before assigning edits. Clean code includes its proposed test changes in the analysis for approval.

Use the bundled [`$test-case-designer`](../../test-case-designer/SKILL.md) when selected by the task rules. For authorized edits, Pudzian writes tests within the approved scope using the saved rules for each affected language and the project's conventions where those rules leave a choice open. Apply the bundled [`$verify-simplify-unit-tests`](../../verify-simplify-unit-tests/SKILL.md) to new or changed unit tests with those same rules, including after fixes.

Build and run relevant checks. Then apply the startup verification rule when applicable. Record readiness evidence and supply it to any assigned reviewers. Distinguish verified results from outstanding checks. Repeat affected checks after corrections, including startup when it can be affected.

## Reports

For Development and both Review modes, follow [the report contract](report.md) when creating, updating, or resuming task records. The startup command saves the first report and asks the default browser to open it. Publish the local browser report at every checkpoint, including before waiting for a decision. The report tables and plan use the task language. Technical records stay in English. For Husarz Fix and Clean code, omit the public tables and all report operations.

## Context handoff

At task entry, verify the recorded checkout before running context checks. If the journal directory contains `.context-handoffs`, follow the [ownership check](context-handoff.md) before refreshing the journal or report.

The lead checks its context on task entry and after each logical operation, before beginning another or waiting for input. A successful one-shot report command includes this check when `CODEX_THREAD_ID` is set. Whenever no report command runs, run `python3 "$HOME/.agents/skills/husarz-development/scripts/context_usage.py" "$task_dir"` directly. An operation ends when the current edit, command, test run, or delegated assignment returns its result. Poll unfinished operations through completion. Exclude monitoring, reporting, and handoff calls themselves from this loop.

On `handoff` (strictly above 60%) with work remaining, collect outstanding results, [save a checkpoint and continue in a new chat](context-handoff.md) in the same checkout. Apply the user's standing handoff instruction from their Codex instructions to every task and subsequent handoff it covers. Proceed without asking for confirmation. If the client cannot create the chat or the user authorization it requires is missing, continue in the current chat. The helper retains the crossing for this chat, so reuse the saved checkpoint on repeated readings.

Apply this workflow to the lead only. Complete a finished task normally. If the measurement returns `unavailable`, use an actual client-supplied context reading when available; otherwise continue with journal checkpoints and retry at the next operation. Never substitute account limits or cumulative tokens.

## User questions at every stage

Whenever the lead asks the user a question, use the native input prompt permitted in the current mode. This includes requirements clarification, plan approval, and decisions raised during review. Give the user the context they need before opening the prompt. Group related questions. For a choice, offer two or three concrete options with tradeoffs, put the recommendation first when applicable, and allow free text. For an open question, request a free-text answer. If the client has no suitable prompt, ask in chat and number any options.

Prefer a blocking prompt such as `request_user_input` when permitted. With `request_user_input_async`, the tool acknowledgement only confirms the question was posted. Keep the same turn and prompt open until the user responds. Use the client's interruptible wait for new input (for example, `clock.sleep` in Codex). If the wait expires, wait again silently. Do not send a final answer or reissue a pending prompt. Resume dependent work once the user's answer resolves the question. A skipped prompt or preselected option supplies no answer.

## Models and delegation

Use the named Husarz roles when delegating. Husarz remains the lead.

| Profile | Task name | Display name | Assignment |
|---|---|---|---|
| `husarz_kubica` | `kubica` | Kubica | Trace existing behavior, dependencies, and tests. |
| `husarz_pudzian` | `pudzian` | Pudzian | Implement authorized changes, run checks, and address review findings. |
| `husarz_kopernik` | `kopernik` | Kopernik | Independently review the assigned changes and verify fixes. |
| `husarz_malysz` | `malysz` | Małysz | Independently review the same changes with emphasis on regressions, failure paths, and test coverage. Verify fixes. |

Use the display name in chat messages, journal entries, and reports in every language. Include it in the report's Current field while a subagent owns the current action. When spawning an agent, pass the ASCII task name from the table as `task_name` and use the exact display name in public text. Select the profile separately when available and give the role in the brief. Reuse the agent for follow-up work within the same role. When resuming older tasks, match agents by their recorded assignment before reusing a thread. Start a fresh thread with the current profile if its role or model settings changed. Keep implementation and review in separate agent threads.

Apply these rules across all task modes. Use only the stages authorized by the entry skill. The role assignments below adapt the [Codex model guide](https://learn.chatgpt.com/docs/models) and [subagent guidance](https://learn.chatgpt.com/docs/agent-configuration/subagents).

For the user-controlled lead chat, recommend Sol (`gpt-6.2-sol`) at `medium` for routine work or Astra (`gpt-6.3-astra`) at `medium` for complex planning across systems. Recommend Astra at `high` for difficult logic or serious failure consequences. Keep requirements, planning, risk assessment, approvals, reconciliation and the final report in that chat.

For routine delegation, match the lead's model and effort on GPT-6.3 Astra or GPT-6.2 Sol, up to `high`. Otherwise start with Sol at `medium`. Adjust for the assignment below, including on follow-up rounds. Pass the selected model and reasoning effort explicitly when spawning. Use `fork_turns="none"` for overrides and supply the scope, relevant context and expected result in the brief.

| Assignment | Selection |
|---|---|
| Kubica · analysis (2) | Use the routine setting for tracing behavior and tests. Use Luna (`gpt-6-luna`) at `high` for narrow, repeatable lookups. Use Astra at `medium` for cross-service tracing and `high` for complex interactions. |
| Pudzian · implementation, testing, fixes and cleanup (6–7, 9–10) | Use the routine setting for local changes and checks. Use Sol at `low` for mechanical edits and formatting, Sol at `high` for well-defined compatibility work or multiple failure paths, and Astra at `high` for difficult logic or high-risk changes. |
| Kopernik · independent review and verification (8–10) | Use Astra at `medium` for routine changes and `high` for complex logic, user-visible behavior, API contracts or writes. Use Sol at `low` for purely mechanical changes. |
| Małysz · regression checks and test coverage (8–10) | Use Sol at `high` to check assumptions, edge cases and test gaps. Keep Sol for every round. If the selected Sol configuration is unavailable, report the blocker. |

Use only `low`, `medium`, `high` and `xhigh`. Never use `max`, `ultra` or `persistent`. Reserve `xhigh` for an exceptionally difficult question with serious failure consequences, such as concurrent payment retries after a partial write. Use Astra for that assignment, or Sol for Małysz. Record the reason in the journal and reassess effort for the next assignment. If the lead exceeds the ceiling, ask for a setting change. If a model is unavailable, disclose the actual selection and respect the ceiling.

When installed, use `$caveman` for communication according to user preferences. When RTK is configured, follow its `RTK.md`. Run commands normally and use `rtk bypass` when condensed output is unusable. Continue the workflow with the user's usual style and shell commands when an optional integration is absent. Include the available, relevant skill names in each assignment.

## Skill versions

Each Husarz skill has its own SemVer in `SKILL.md` under `metadata.version` and a sibling `CHANGELOG.md`. Record pending changes under `Unreleased`. At release, update the skill version and move those changes into a dated entry for that version. Use PATCH for compatible fixes, MINOR for compatible extensions, and MAJOR for incompatible behavior or resume-format changes.

Record the name and version of every Husarz skill used, including the version of `husarz-development` supplying shared instructions. On resume, retain its initial version and note any version change. If the new version is incompatible with the approved plan or saved state, preserve existing records and agree on how to continue. Number plans independently of skill versions.
