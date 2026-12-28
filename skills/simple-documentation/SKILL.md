---
name: simple-documentation
description: Write, simplify or review technical documentation in plain Polish or English. Use for READMEs, setup guides, operating instructions, troubleshooting, API references and technical explanations.
metadata:
  version: "0.1.0"
---

# Simple documentation

Make the reader's next action or decision clear. Keep enough detail to carry it out. A precise explanation can take several paragraphs.

## Set the scope

Identify who will read the document, what they already know and what they need to do or understand. Use the request, nearby documentation and applicable project rules. In Husarz, follow the rules saved for the task.

- **Write or update** — Check the relevant code, configuration, tests or supplied material. Describe the behavior readers can rely on in the target version. Separate planned features from available ones.
- **Simplify** — Keep the author's meaning and the requested scope. If the source conflicts with the project, flag the discrepancy. Make factual corrections when the request covers them.
- **Review only** — Leave files unchanged. Report the most consequential issues first. Give the location, likely misunderstanding, evidence and a concrete fix. Mark anything that still needs confirmation.

## Choose the language

Follow explicit language requirements. Otherwise, keep the target document's language. For a new file, follow the application's documentation for the same audience. Default to Polish when there is no clear precedent. The conversation and the document can use different languages.

Read the guide for the target text. For bilingual work, apply each guide to its own sections. Keep commands, paths, identifiers, UI labels and quoted errors in their original form.

- [Polish](references/polish.md) covers natural phrasing, technical terms and common bureaucratic expressions.
- [English](references/english.md) covers plain English, precise conditions and README wording.

## Draft and revise

Every README starts with **Basic information** and **Links**, in that order, immediately after the project title and any banner. Put all configuration details in the final **Configuration** section. Use the document's language for these headings.

Keep the README self-contained. Organize its content into sections in the same file. Do not split it into companion documents. Omit migration names, commands, prerequisites, upgrade steps and rollback instructions before and after release.

1. For a new document, a restructure or a completeness review, use [Documentation structure](references/documentation-structure.md). Every full README and workflow guide must include a simple diagram of the main successful path. Use a Mermaid `flowchart` for every process diagram. Cover error handling in a separate section. Give each main mode a usable example. For a small edit, keep the surrounding structure and scope.
2. Apply [Writing style](references/writing-style.md) to the requested text. In READMEs, prefer short noun phrases for headings and a neutral, descriptive voice. Address the reader directly only when it makes an action or warning clearer. Explain unfamiliar terms where readers first need them.
3. After drafting, make a separate editing pass with the [Editing checklist](references/editing-checklist.md). Use the same checks to assess an existing document during review. Check only what applies to the change.

Return the requested document, edits or findings. Keep the checklist internal unless the user asks for it. Report material gaps in verification separately from the finished prose.
