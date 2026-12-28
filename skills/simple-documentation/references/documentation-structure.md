# Documentation structure

Choose the structure from the reader's task. When a reference document is supplied, study what it covers and how readers find answers. Check each fact against the target project.

## Order README sections

After the title and any project visual, use these first two level-two headings in order.

1. **Podstawowe informacje** in Polish or **Basic information** in English. State the project's purpose, audience and main capabilities here. Keep the introduction short.
2. **Linki** in Polish or **Links** in English. Group useful, verified destinations such as the application, monitoring, API reference and project guides. Label environments clearly. If external destinations are unavailable, link to repository files or relevant sections of the README. Never invent URLs.

Follow the links with the first useful task. Organize the remaining workflows, examples, troubleshooting and tests around the reader's needs.

Put configuration last under **Konfiguracja** in Polish or **Configuration** in English. Group required and optional settings by component. If a workflow depends on configuration, state the prerequisite and link to the relevant subsection before the first dependent step. Keep warnings next to the affected actions. If the project has no settings, omit the empty section.

## Choose a purpose for each section

| Reader's question | What to provide |
|---|---|
| What can I do with this project? | State its purpose, intended users and main capabilities in concrete terms. Give a representative use case. |
| How can I try it? | Walk through one small working example. Give a starting state, exact inputs and a visible result at each useful checkpoint. |
| How do I complete a task? | Name the goal and prerequisites. Give numbered steps in order, the expected result and the relevant alternatives. |
| What does this setting or endpoint accept? | Organize facts by the exact key, operation or parameter. Show accepted values, units, defaults, required fields and limits where known. |
| Why does it work this way? | Start with the behavior or decision. Explain its cause, constraints and practical consequences. Include alternatives only when they help the reader decide. |
| What went wrong? | Start with the symptom or exact error. Give a check that distinguishes likely causes, the appropriate fix and how to confirm recovery. |

Link to longer operating guides and API references where readers need them. Keep essential instructions and warnings on the page where the action occurs.

## Give each main mode a usable example

For a full README, identify the main ways people use the product from its public entry points, help, task descriptions and tests. Distinguish those modes from supporting tools and individual flags.

Give each main mode a realistic command, prompt, request or sequence of UI actions. State the starting conditions and the expected result. A table of mode names alone leaves the reader guessing what to enter. The first-use example counts toward coverage.

Reuse one scenario across related modes so readers can see what changes. For example, show how to preview an import and how to apply it. Make clear which action writes data and how to confirm the outcome. Keep independent examples self-contained or explicitly name the step they depend on.

## Show how the application works

Always include a Mermaid `flowchart` in a full README or workflow guide, even if the project has no visual assets. Place it near the first explanation of how the application works. Reuse an accurate, simple Mermaid flowchart or create one from the implementation. Put the flowchart in a fenced `mermaid` code block. Keep the Mermaid source in the document even when the target cannot render it.

Trace one typical success from the trigger to the result the reader can observe. Use short labels in the document's language. Keep only the steps needed to explain the flow. For background work, distinguish acceptance from completion. If another main workflow differs substantially, give it its own small diagram.

Explain the result in nearby text. Keep errors, retries and recovery branches out of the diagram. Move those details to the troubleshooting section. Keep essential warnings directly before the actions they concern.

## Cover the whole workflow

For each important workflow, follow one realistic case from start to finish.

1. Establish who can start it, where to work, what triggers it and which inputs or permissions are required.
2. Describe the common path in order. Separate manual steps from automatic processing. At each decision, name who decides, what they see and what each choice changes. State any irreversible effect before the relevant command.
3. Show where the result appears and how to confirm it. For background work, distinguish acceptance, progress and completion. Explain states that require action.
4. Link to the relevant troubleshooting instructions where a rejection, partial result or interruption can affect the next step.

Trace the business outcome beyond the command. For example, an accepted refund request may still need approval. Explain where the requester sees the decision and when the balance changes, if the sources establish those facts. Describe shared steps once and give each mode's differences next to its example.

For an API, connect the request to its response and any later side effects. For configuration, explain where to set a value, which source takes precedence and when a change takes effect. For deployment, include readiness checks and documented rollback steps when relevant. Omit unsupported claims.

## Help readers diagnose failures

Look for concrete failure paths in validation code, error messages, tests and support notes. Group them in a separate section by symptom. Prioritize common blockers and mistakes that could lose work. For partial or interrupted work, state what was saved, what can change and how to resume safely.

For each symptom, quote the stable part of the error when useful. Give a specific check, explain how to interpret it, then give a safe remedy and a sign of success. State where to run diagnostic commands. If several causes fit, distinguish them before recommending a fix.

For example, when an export refuses to overwrite a file, check the destination path, choose an unused name and confirm that the new file contains the expected rows. Avoid advice to delete existing output or retry a write when the outcome is uncertain.

## Use the project's visual material

Inspect the project's documentation assets and nearby pages. Open candidate images to confirm what they show. For a full README, reuse a current project banner or logo near the title when it identifies the project and fits the layout. Place a relevant screenshot, diagram or sample report next to the step or outcome it explains.

Use repository-relative paths with the correct case. Write alt text that conveys the useful information. Keep commands, warnings and key outcomes in text. Link to a full-size image if a preview hides essential details. Skip outdated, sensitive or unrelated material. Leave the assets untouched unless editing them is in scope.

## Make information easy to find

- Use a single page title for a standalone Markdown page. Keep heading levels in order. Use specific link text and preserve existing anchors where possible.
- Number ordered actions. Use bullets for independent features, conditions and exceptions. Keep a short explanation in prose.
- Use tables for comparable values. If a cell needs a procedure, link to it or move the steps below the table.
- Format literal names, flags and inline commands as code. Use bold for exact UI labels where consistent with the document.
- Put runnable examples in fenced blocks with the correct language. Name the shell and working directory when they affect the command. Separate commands from output. Explain placeholders before use. Use safe sample data.

## Keep updates focused

Describe the target version. For an unreleased feature, document the current design and omit the history of earlier drafts. For a released change, include the impact and any required action. Keep unrelated refactoring history out of usage instructions.
