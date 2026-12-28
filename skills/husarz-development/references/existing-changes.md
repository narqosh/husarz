# Existing changes

Apply this procedure to both direct Review skills and Clean code. Husarz Fix uses only [Start and resume](#start-and-resume) with the requested scope. Skip Development stages 1–7. Use the [shared instructions](common.md) for all checkpoints.

## Select the scope

Use `git --no-optional-locks` for every Git inspection, including discovery, snapshot checks, record location checks and resume. Include this requirement in every subagent brief.

Honor an explicit file, directory, diff or commit scope. Otherwise inspect `git --no-optional-locks status --short --untracked-files=all`, `git --no-optional-locks diff --cached` and `git --no-optional-locks diff` and include staged, unstaged and new nonignored files. Account for deletions, renames and partially staged changes. Inspect within scope and follow necessary references. If no changes exist and no scope was supplied, ask for a target and wait. For a requested revision that cannot be edited in this checkout, identify the intended editable target before making changes.

Capture the [snapshot](common.md#snapshot) before bookkeeping. Exclude local task artifacts. Distinguish index and worktree changes in snapshots, agent briefs and findings. Identify both when an issue affects both.

## Staged findings

In Review (with fixes) and approved Clean code, make corrections in the worktree and preserve the index and user changes. An issue may remain staged after a correction or already be absent from the worktree. Keep either finding open, record the worktree state and explain the user's next step to update the index. An unchanged staged issue alone requires no further fix or review round. When only these findings remain, ask the user to update the index or explicitly close with the recorded limitations. Keep these findings open on closure.

## Start and resume

For a new task follow steps 1–2. On resume go directly to step 3.

1. Load [project rules](common.md#project-rules) in read-only mode. Leave project files and Git metadata, including `.gitignore` and `info/exclude`, untouched during setup. Use `.husarz/tasks/` when the intended records are untracked and already ignored. Otherwise choose a private, user-writable location outside Git worktrees. Use `<private-base>/<checkout-name>/.husarz/tasks/<task>` there to retain the project name in the report. Prefer durable storage. If only temporary storage is writable, disclose the location and its limited retention. If no safe location is writable, report the blocker and keep the checkpoint in chat until records can be saved safely.
2. Start the journal at stage 8 for Review or at analysis for Husarz Fix and Clean code. Record the goal, scope, snapshot, checks already available and their limits. Save the selected rules as `rules-v1.md` before delegation. Record its absolute path in the journal in place of a plan link. Give agents the criteria, scope and that exact file. During direct review, treat rules about implementation, testing and startup as evidence criteria and report missing evidence without running edits or setup to obtain it. For authorized edits, follow the shared [verification and test scope](common.md#verification).
3. On resume use the recorded scope, snapshot, rule file and decision. Keep a pending decision pending. On a user-approved scope or rule change, preserve prior evidence and decisions, save any new rules under the next number and reassess affected work before continuing. Never transfer approval to a different proposal.
