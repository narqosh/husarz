# Local browser report

Keep the technical journal in English. The browser report reads the journal's public `## Report ...` tables and the canonical plan, both in the task's conversation language. Update them in the same checkpoint as the facts they present. Keep private agent notes, code, diffs, and raw logs in the technical journal. Include concrete references in plans wherever they support verified findings.

In the plan, report title, goal, and event summaries, use single backticks for exact code references, paths, types, literals, and error messages. Use double asterisks for proper names such as products and projects. For example, write “The **Common** library calls `SmbClientWrapper.Connect` and returns `false`.” Mark names explicitly when writing new records. The renderer also recognizes common identifier patterns in older prose.

Put a file citation in its own sentence after the finding. For example, write “The report reads the task journal. Source: `scripts/report.py`, `read_task`.” The renderer recognizes `Source:`, `Sources:`, `Źródło:`, and `Źródła:`. If a citation includes line numbers, keep each number beside the symbol it identifies.

## progress.md

- `Report overview` uses the exact columns `Key` and `Value`. The generator requires nonempty values for `Language`, `Title`, `Current`, and `Next`. Use a language tag such as `pl` or `en`. Fill in `Goal` for the summary, which displays the title and goal. The journal keeps `Current` and `Next` for resuming work. To show a pending decision on the page, mark the stage `waiting` and describe the choice in the plan or the relevant review finding. At completion, record what was verified and any remaining limitation.
- `Report stages` uses `Stage` (1–10) and `State`. Keep all ten rows. Mark the single current stage `active`, `waiting`, or `blocked`; use `pending`, `done`, or `skipped` elsewhere. After completion, every row is done or deliberately skipped. On a return to an earlier stage, mark invalidated checks pending and restore the actual current state. Keep historical decisions.
- `Report events` uses `Stage`, `Kind`, and `Summary`, one event per row in chronological order. Use `decision` for a decision and its reason, `change` for what changed in the goal, plan, or expected behavior, and `accepted-risk` only for a risk explicitly accepted. Include the scope and consequence of the acceptance. Keep open risks in the plan or explain a pending decision under Current. Summarize the user-visible outcome of a change.
- Append decisions and changes in the order they happen, including when returning to an earlier stage. They share one increasing sequence across both sections.
- `Report review` uses `Status`, `Priority`, `Finding`, and `Outcome`. Assign priority by impact: `high` for severe impact, `mid` for moderate impact, and `low` for minor issues. Preserve the priority when the status changes. Leave priority empty for a clean review. Older three-column tables still render without priority. Keep one row per distinct finding, updating it at each checkpoint. In `Finding`, name every reviewer who raised the issue and describe its impact in the task language. Use `open` with the next action, `waiting` with the options and tradeoffs for the user, `fixed` with the verified correction, or `skipped` with the reason and any user decision. Record one `clean` row only when both reviewers finish the round with no findings. Name both reviewers and state what they checked. On resume, add this table to older journals when review results are available.
- The review card appears from the first checkpoint. While stage 8 is pending, the card explains when review will happen. Recorded results replace the placeholder. Findings appear in priority order, from high to low. Rows without a priority follow the ranked findings.
- English and Polish interface labels are built in. For another conversation language, supply a `## Report labels` table with `Key` and `Value` columns. Use the keys from the English entry in [labels.json](../assets/report/labels.json) and localize the values. Keep schema keys and status codes in English.
- Keep each table cell on one line. Escape literal pipes with a backslash. Keep schema values and localized interface labels in plain text.

## plan.md

- Start with `# Plan vN`, using a positive integer for `N`. Put `<!-- plan-status: draft -->`, `<!-- plan-status: pending -->`, or `<!-- plan-status: approved -->` on the next nonblank line. Leave those identifiers as written. Record explicit approval as a stage 5 decision naming the exact plan, and update the status on the same checkpoint.
- Keep the first section heading `## TL;DR` in every language. Localize the remaining headings and all content from [the template](../assets/plan.md). The full body is public. Use paragraphs, `##` headings, `-` lists, and consecutively numbered lists beginning at `1.`. Separate blocks with blank lines and keep each list item on a single line. The report renders the plan offline. Cite findings using a specific file and line or symbol, or the equivalent for a check result or version history. Use this same body when presenting the plan in chat.
- Place an architectural visual beside the steps it explains. Use a fenced `text` block for a text diagram. For a generated image, save a PNG beside `plan.md` and embed it on its own line, for example `![Proposed service boundaries](architecture-v1.png)`. Use a simple filename with letters, digits, hyphens, or underscores. Give a revised image a new filename. In chat, resolve the same image to its absolute local path for inline display.
- The expanded plan shows the TL;DR as its first section. The details section is initially collapsed and shows the plan number and localized approval status in its summary. The open page preserves its expansion state when the report refreshes. If `plan.md` does not exist yet, the report shows the localized placeholder.
- To resume an older task, translate its complete current plan to the task language and adopt the current template. Preserve historical decisions and private notes in the technical journal. Keep the existing plan number and recorded approval when only the format or language changes. If an earlier record does not support a verified finding or assumption, leave it explicitly empty or verify it before stating it. A material change requires approval of the next plan. Until migration, the generator displays only the public `Report plan` steps from the old format.
- For an older task without journal report tables, append the missing tables from the template and populate them from existing records. Mark only stages, decisions, and risk acceptances supported by the record. If a completed stage's disposition is unclear, reconcile it with the task evidence before publishing the timeline.

## Generate and refresh

After verifying the task directory is ignored and filling in `progress.md` for a new task, run the startup command with Python 3.9 or later. Set `task_dir` to the absolute task directory to run the command from any working directory. Resolve the script relative to the installed skill. With `--open-on-create`, the generator asks the default browser to open the saved report when either output file was missing. If the browser cannot open, the report remains saved and the helper prints a warning. Link the absolute local path to `report.html` in chat, including when opening succeeds.

```sh
python3 "$HOME/.agents/skills/husarz-development/scripts/report.py" --open-on-create "$task_dir"
```

In Windows PowerShell use the same arguments with the installed Python 3 interpreter:

```powershell
py -3 "$HOME/.agents/skills/husarz-development/scripts/report.py" --open-on-create "$task_dir"
```

For later checkpoints, omit `--open-on-create`. Substitute `python` for `py -3` if the Python launcher is unavailable.

After each update to the journal or plan, including immediately before waiting for an answer and after recording one, run the regular checkpoint command. Use it on resume before continuing and link the report in chat. Check the exit status. If validation fails, correct the affected record and retry. The previous valid report remains readable.

```sh
python3 "$HOME/.agents/skills/husarz-development/scripts/report.py" "$task_dir"
```

Keep `report-version.js` and any PNG referenced by the plan beside `report.html`. A visible tab checks the version signal about every 2.5 seconds and reloads when the rendered content changes. Each task can be viewed offline. During manual edits, `--watch` checks `progress.md` and `plan.md` every second. Stop it with Ctrl+C. Use the one-shot command for agent checkpoints. When `CODEX_THREAD_ID` is set, a successful one-shot command prints the context check result after the report path.
