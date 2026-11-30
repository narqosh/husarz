# Local browser report

Keep the technical journal and canonical plan in English. In their dedicated `## Report ...` Markdown tables maintain a concise, user-facing view in the task's conversation language. These tables supply the browser report. Maintain them in the same checkpoint as the facts they summarize. Never populate the view with code, diffs, paths, commit IDs, raw commands, raw logs, or private agent notes.

## progress.md

- `Report overview` uses the exact columns `Key` and `Value`. Set `Language` to a language tag such as `pl` or `en`; fill `Title`, `Goal`, `Current`, and `Next` with concise public text. Say when work is waiting for a user decision or verification. At completion, record what was verified and any remaining limitation.
- `Report stages` uses `Stage` (1–10) and `State`. Keep all ten rows. Mark the single current stage `active`, `waiting`, or `blocked`; use `pending`, `done`, or `skipped` elsewhere. After completion, every row is done or deliberately skipped. On a return to an earlier stage, mark invalidated checks pending and restore the actual current state. Keep historical decisions.
- `Report events` uses `Stage`, `Kind`, and `Summary`, one event per row in chronological order. Use `decision` for a decision and its reason, `change` for what changed in the goal, plan, or expected behavior, and `accepted-risk` only for a risk explicitly accepted. Include the scope and consequence of the acceptance. Keep open risks in the internal plan or explain a pending decision under Current. Summarize the user-visible outcome of a change.
- English and Polish interface labels are built in. For another conversation language, supply a `## Report labels` table with `Key` and `Value` columns. The optional `stage1-description` through `stage10-description` keys add short explanations to the timeline. Use all remaining keys from the English entry in [labels.json](../assets/report/labels.json) and localize the values. Keep schema keys and status codes in English.

## plan.md

- `Report plan` uses `Revision` and `Step`. Give every row the same current revision number. Write ordered steps in user-facing terms in the conversation language. Update these rows when presenting a new revision. Record approval as a stage 5 decision with the revision number. Keep the table empty while drafting if there are no steps yet. The report also works before plan.md exists.
- Keep each cell on one line. Escape literal pipes with a backslash. Report values are plain text.
- For an older task without report tables, append the missing tables from the templates and populate them from its existing records before building. Preserve the original journal, approved revision, and historical record. Mark only stages, decisions, and risk acceptances supported by the record. If a completed stage's disposition is unclear, reconcile it with the task evidence before publishing the timeline.

## Generate and refresh

After verifying the task directory is ignored, run the helper with Python 3 from any working directory. Resolve the script relative to the installed skill.

```sh
python3 "$HOME/.agents/skills/husarz-development/scripts/report.py" "$task_dir"
```

Run once at task creation and again after each update to the journal or plan, including immediately before waiting for an answer and after recording one. On resume, refresh before continuing. Check the exit status. If validation fails, correct the affected table and retry. The previous valid report remains readable.

Link the absolute local path to `report.html` in the chat as soon as it is created and on resume. The report opens directly in a browser. Keep the generated sibling `report-version.js` beside it. An open, visible tab checks that file about every 2.5 seconds and reloads when the published version changes. Each task has its own files. No server or external resources are needed. For continuous preview during manual Markdown edits, the same command accepts `--watch`; stop it with Ctrl+C. Normal agent checkpoints use the one-shot command.
