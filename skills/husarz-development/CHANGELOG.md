# husarz-development changelog

## Unreleased

- Limit automatic review to three rounds per task. Persist round assignments and require an explicit decision before another round.

- Store each plan revision in its own Markdown file and display saved versions oldest first in the offline report, including legacy plans.
- Show decisions and scope changes in one chronological list, time since publication in the header, and reviewer portraits on attributed findings.

Planned first release: `0.1.0`.

- Ship the workflow and five supporting skills together on macOS and native Windows. The installer recommends missing optional integrations and links to their repositories. The workflow runs with any combination of these integrations.

- Both .NET reviewers verify LINQ translation, the reason for any raw SQL, and explicit status lists in metrics.

- Plans that change architecture illustrate the proposal with a text diagram or a labeled image in the approval chat and offline report.
- Keep user questions open until answered at every stage, including requirements clarification and review. Show the complete plan in chat before opening its approval prompt.
- Require an explicit developer choice before taking on maintenance of a dependency fork, vendored source, or another release package.

- Ten-stage development workflow with plan approval, .NET skills, testing, and independent review.
- Kubica handles discovery and Pudzian implements. Kopernik and Małysz review the same changes independently in parallel. Małysz uses GPT-6.2 Sol at `xhigh` for every review. The lead reconciles both reports and decides which findings require fixes.
- The English technical journal preserves the task language, approved plan version, decisions, and next action across chats.
- Each `Plan vN` uses the task language in its canonical file, approval chat, and report. Every approval request shows user requirements, sourced repository findings, and assumptions that the user can correct.
- Each plan opens with a TL;DR. The HTML report displays the same summary as the first section inside the expandable plan.
- A local report shows stage progress, the complete collapsible plan, decisions, and accepted risks. The first report of a new task opens in the default browser. A visible tab refreshes when public progress or the plan changes and keeps the plan's expansion state.
- Review findings show their current disposition, verified fixes, and reasons for skipping. Material review decisions go to the user. Decisions and changes share a chronological sequence. Event card text uses 14 px at the default font size.
- Decisions, scope and plan changes, and accepted risks each appear as individual tiles labeled with their stage.
- The stage list fills the left edge of the window, or the top of a phone screen. The report logo appears above the stage heading. The list scrolls to the current stage and to the bottom when the task finishes. The scrollable report opens with one summary card containing the task title and goal.
- When the reader allows motion, a small ring pulses around the active stage number. Public report text supports inline code and bold names, including automatic code styling for recognizable identifiers in existing records.
- Inline code in reports uses light gray text on a dark gray background with a thin gray border.
- Reports display Polish and English source citations beneath the finding, with distinct file paths, symbols, and line references.
- The report logo pairs a white rider with a light, letter-spaced uppercase Husarz wordmark underlined in red.
- When the lead chat exceeds 60% context usage with work remaining, Husarz collects outstanding results and saves a checkpoint. It resumes in a fresh chat in the same checkout when the client supports and authorizes creation. Otherwise, it provides manual resume instructions.
