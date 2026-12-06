# Local browser report

Keep the technical journal in English. The browser report reads the journal's public `## Report ...` tables and the saved plan versions, both in the task's conversation language. Update them in the same checkpoint as the facts they present. Keep private agent notes, code, diffs, and raw logs in the technical journal. Include concrete references in plans wherever they support verified findings.

In the plan, report title, goal, and event summaries, use single backticks for exact code references, paths, types, literals, and error messages. Use double asterisks for proper names such as products and projects. For example, write “The **Common** library calls `SmbClientWrapper.Connect` and returns `false`.” Mark names explicitly when writing new records. The renderer also recognizes common identifier patterns in older prose.

Put a file citation in its own sentence after the finding. For example, write “The report reads the task journal. Source: `scripts/report.py`, `read_task`.” The renderer recognizes `Source:`, `Sources:`, `Źródło:`, and `Źródła:`. If a citation includes line numbers, keep each number beside the symbol it identifies.

## progress.md

The private `Review rounds` table records each pair of assignments, its snapshot and results. At the round limit, publish the unresolved findings, mark the current stage waiting, and record the user’s decision as a report event.

The report displays the project directory name in uppercase below the Husarz logo. For tasks in `.husarz/tasks/`, the project directory is the one containing `.husarz`. For records stored elsewhere, the generator uses the nearest Git repository root or, outside a repository, the directory containing the records.

- `Report overview` uses the exact columns `Key` and `Value`. The generator requires nonempty values for `Language`, `Title`, `Current`, and `Next`. Use a language tag such as `pl` or `en`. Fill in `Goal` for the summary, which displays the title and goal. The journal keeps `Current` and `Next` for resuming work. To show a pending decision on the page, mark the stage `waiting` and describe the choice in the plan or the relevant review finding. At completion, record what was verified and any remaining limitation.
- `Report stages` uses `Stage` (1–10) and `State`. Keep all ten rows. Mark the single current stage `active`, `waiting`, or `blocked`; use `pending`, `done`, or `skipped` elsewhere. After completion, every row is done or deliberately skipped. On a return to an earlier stage, mark invalidated checks pending and restore the actual current state. Keep historical decisions.
- `Report events` uses `Stage`, `Kind`, and `Summary`, one event per row in chronological order. Use `decision` for a decision and its reason, `change` for what changed in the goal, plan, or expected behavior, and `accepted-risk` only for a risk explicitly accepted. Include the scope and consequence of the acceptance. Keep open risks in the plan or explain a pending decision under Current. Summarize the user-visible outcome of a change.
- Append decisions and changes in the order they happen, including when returning to an earlier stage. They share one increasing sequence in the decisions section. Decision tiles are blue and change tiles are purple. Explicitly accepted risks have their own section and numbering.
- `Report review` uses `Status`, `Priority`, `Reviewers`, `Finding`, and `Outcome`. In `Reviewers` list the stable IDs `kopernik`, `malysz`, or both separated by a comma. Record who raised the finding. For a clean round, list both reviewers. Their bundled portraits appear at the top right of the tile. Assign priority by impact: `high` for severe impact, `mid` for moderate impact, and `low` for minor issues. Preserve the priority when the status changes. Leave priority empty for a clean review. Older three- and four-column tables still render. An explicit reviewer attribution at the start of a legacy finding can supply its portraits. Names mentioned only in the outcome do not establish authorship. Keep one row per distinct finding, updating it at each checkpoint. In `Finding`, name every reviewer who raised the issue and describe its impact in the task language. Use `open` with the next action, `waiting` with the options and tradeoffs for the user, `fixed` with the verified correction, or `skipped` with the reason and any user decision. For a rule lacking sufficient evidence, use an `open` row. In the task language, mark the rule unverified in `Finding` with its ID and identify the missing evidence and next check in `Outcome`. If the user accepts closure without the evidence, retain the unverified verdict in that row. Record one `clean` row only when both reviewers finish with no outstanding findings or unverified rules. Name both reviewers and state what they checked. On resume, add this table to older journals when review results are available.
- The review card appears from the first checkpoint. While stage 8 is pending, the card explains when review will happen. Recorded results replace the placeholder. Findings appear in priority order, from high to low. Rows without a priority follow the ranked findings.
- English and Polish interface labels are built in. For another conversation language, supply a `## Report labels` table with `Key` and `Value` columns. Use the keys from the English entry in [labels.json](../assets/report/labels.json) and localize the values. Keep schema keys and status codes in English.
- Keep each table cell on one line. Escape literal pipes with a backslash. Keep schema values and localized interface labels in plain text.

## Plan files

- Create a separate `plan-vN.md` for every revision. Match the filename to the heading and keep previous versions and their illustrations in the task directory. Stage each complete version or status update in a same-directory temporary file, such as `plan-v2.tmp`, then atomically replace the destination. This keeps incomplete writes out of the report watcher. Start with `# Plan vN`, using a positive integer for `N`. Put `<!-- plan-status: draft -->`, `<!-- plan-status: pending -->`, or `<!-- plan-status: approved -->` on the next nonblank line. Leave those identifiers as written. Record explicit approval as a stage 5 decision naming the exact plan, and update the status on the same checkpoint.
- Save the matching `rules-vN.md` beside each new plan before publishing it. Use a standalone link such as `[Project rules](rules-v1.md)` in the plan. Keep all versions beside the report so each historical link opens its own rules.
- Keep the first section heading `## TL;DR` in every language. Localize the remaining headings and all content from [the template](../assets/plan.md). The full body is public. Use paragraphs, `##` headings, `-` lists, and consecutively numbered lists beginning at `1.`. Separate blocks with blank lines and keep each list item on a single line. The report renders the plan offline. Cite findings using a specific file and line or symbol, or the equivalent for a check result or version history. Use this same body when presenting the plan in chat.
- Place an architectural visual beside the steps it explains. Use a fenced `text` block for a text diagram. For a generated image, save a PNG beside the plan files and embed it on its own line, for example `![Proposed service boundaries](architecture-v1.png)`. Use a simple filename with letters, digits, hyphens, or underscores. Give a revised image a new filename. In chat, resolve the same image to its absolute local path for inline display.
- Plan history shows each available version once, in ascending numeric order, oldest first. Each card identifies its version and recorded status. The last (latest) plan starts expanded, with the TL;DR at the top. Older versions can be opened individually. A task without a plan shows the localized placeholder. A surviving `plan.md` contributes its recorded version. A numbered file takes precedence when both represent the same version.
- To resume an older task, use its highest recorded plan version. When converting its public content to the current template and task language, save it in the matching numbered file. Preserve its legacy source and omit private notes from the public plan. Preserve historical decisions and private notes in the technical journal. Keep the existing plan number and recorded approval when only the format or language changes. If an earlier record does not support a verified finding or assumption, leave it explicitly empty or verify it before stating it. A material change requires approval of the next plan. Until migration, the generator displays only the public `Report plan` steps from the old format.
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

The generator coordinates overlapping builds with a per-task `.report.lock` file. Leave it in place while generators are running. The operating system releases the lock when the writer exits. A subsequent build reconciles the page and its revision signal after an interrupted write.

Keep `report-version.js` and any PNG referenced by the plan beside `report.html`. The report header displays time since the last changed public report was published. Reopening the report or rebuilding after a private journal change preserves that timestamp. A visible tab checks the version signal about every 2.5 seconds and reloads when the rendered content changes. Each task can be viewed offline. During manual edits, `--watch` checks `progress.md`, the legacy `plan.md`, and all `plan-vN.md` files every second. Stop it with Ctrl+C. Use the one-shot command for agent checkpoints. When `CODEX_THREAD_ID` is set, a successful one-shot command prints the context check result after the report path.
