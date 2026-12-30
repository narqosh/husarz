---
name: husarz-development
description: Lead a development task from requirements and plan approval through implementation, testing, and independent review. Use to start or resume a Development task in a Git repository.
metadata:
  version: "1.2.0"
---

# Development

Before the user approves the current `Plan vN`, inspect the project and write local task records. Wait for explicit approval before changing project code.

Use `husarz-development` as the task mode. Read and follow the [shared instructions](references/common.md) before startup. Use the [review procedure](references/review.md) for stages 8–10.

## Plans and project rules

At stage 3 create `plan-v1.md` from the [plan template](assets/plan.md). On resume, read the journal and the plan with the highest numeric version across `plan-vN.md` files and the surviving legacy `plan.md`. A numbered file takes precedence for the same version. Honor approval for the same `Plan vN`. If approval was pending, return to that decision. When adapting an older plan, save its public content in the matching numbered file. Preserve the legacy source and keep private notes in the journal. A format or language change alone preserves its number and approval.

For each new `plan-vN.md`, save the [selected rules](references/common.md#project-rules) in a sibling `rules-vN.md` with the same number before publishing the plan. Reference it with one standalone relative link in the plan. Use the task language for the label. In the approval chat, resolve the link to the absolute local path.

Approval covers the rules file linked by that exact plan. On resume or handoff, follow the approved plan’s link even if newer rules files or overrides exist. For a previously approved plan with inline rules, use its recorded criteria. To change the rules, present the next numbered plan with its own rules file for approval.

## Interactive planning

During requirements, planning, risk assessment, and plan approval, use the client's native Plan mode if a supported mode-switch control is exposed to the agent. When mode changes are user-controlled, proceed with the planning stages and offer the client’s Plan mode shortcut only if it is needed. Respect active mode restrictions on edits: if Plan mode prevents writing records or building a report, hold the pending checkpoint in chat and persist it when writes become available. Never claim a mode switch based on a chat message.

## Choose the unit test scope

During stage 3, ask the user which unit test changes to include in the plan. Offer three choices in the task language and use the repository findings to explain what each would cover:

- **Full scope** — add or update all unit tests the task would normally require under the project rules.
- **Minimum scope** — include only essential unit test changes. Name the specific cases or existing tests that need attention.
- **No unit test changes** — leave unit test files untouched.

Wait for the user's choice before presenting the plan for approval. If they already specified the scope, use that answer. Record it under **User requirements** and apply it when selecting rules, writing the implementation steps, and reviewing coverage. Keep the choice across revisions and resumes unless the user changes it. Running relevant existing tests remains part of verification at every scope.

## Present each plan for approval

Number plans `Plan v1`, `Plan v2`, and so on in every language and surface. For each approval request, including after feedback or a resume, present the current plan in chat under its exact title. Use the current `plan-vN.md` as the source for both the chat and the browser report. Each revised proposal gets a new file, incrementing the highest existing version. Preserve earlier files, their statuses and their referenced images. Update the status in the current version’s file when approval is granted. Write the complete plan or status update to a temporary file in the task directory, then atomically replace the destination (for example with Python’s `os.replace`). Use a temporary name such as `plan-v2.tmp` that the report watcher ignores. Start every plan with `## TL;DR`. In a few short sentences or bullets, explain the goal, the proposed change, and the expected outcome. Mention a material risk or decision if it affects approval. Update the summary whenever the plan changes. Show the steps, acceptance criteria, risks, and open decisions, with these three distinct sections in the task language:

- **User requirements.** State what the user asked for or explicitly decided.
- **Verified repository findings.** State what Husarz checked and cite the file and line or named symbol for each finding. Use an equally specific source for evidence from version history or a check result.
- **Assumptions to correct.** State each working assumption as a concrete proposal and invite corrections before approval. Explicitly say when any section has no entries.

When a plan changes component responsibilities, dependencies, data flow, or deployment boundaries, illustrate the change before approval. Show the affected components and how they will interact. Include the current arrangement alongside the proposal when it helps explain the difference. Label the visual in the task language and add a sentence explaining what changes for the user or the system.

Choose the format yourself. Use a fenced text diagram for a flow or a few relationships. Generate a labeled image when spatial layout or several interacting groups are easier to follow visually. Follow the [plan visual formats](references/report.md#plan-files) so the same visual appears in the canonical plan, approval chat, and offline report. Revise it whenever the proposed architecture changes. Omit it for tasks without an architectural change.

Ask the user to resolve a choice that materially changes the scope, product behavior, acceptance criteria, or accepted risk before asking for approval. Label an unresolved choice as open.

Treat a new ongoing maintenance or release obligation as a developer decision. Examples include maintaining a dependency fork, vendoring third-party source, or publishing another package. Present the simplest viable option and its limitation alongside the proposed change, what the team would maintain, and how it would affect releases or consumers. Ask the developer to choose before introducing that obligation. Approval of a plan that explicitly names the approach and its consequences covers that choice. If the obligation emerges during implementation, pause the affected work and return to the developer with those options.

Set the plan to pending and refresh the report. Send the **complete plan** in one visible commentary message. Only after that message, open a single decision prompt offering “Approve Plan vN” and “Request changes” in the task language.

Only explicit approval of the current plan authorizes implementation. A preselected option, a skipped prompt, silence, a timeout, or leaving Plan mode keeps the plan pending. Record approval against the exact version. On a request for changes, collect any missing feedback, revise the plan, and repeat the same presentation and decision sequence for the next version.

## Formatting before verification

At stage 6, include the bundled [`$clean-code-separations`](../clean-code-separations/SKILL.md) and the approved rules in Pudzian’s brief. Have Pudzian apply it as the last code edit before stage 7 builds and tests. Cover the entire eligible task diff, including new files and tests. Respect project overrides and exclusions. Repeat after corrections and any later edits before presenting the implementation again. The stage 10 cleanup still applies.

## Implementation rule check

After implementation and stage 7 verification, Husarz checks the entire tested change, including new files, against the saved rules linked from the approved plan. Use the same [snapshot identity](references/common.md#snapshot) as the first review. Inspect the code, callers and check results directly. Apply the [clean code checks](references/common.md#clean-code-checks). Passing tests or Pudzian’s summary alone cannot establish compliance.

Verify the formatting pass on the tested snapshot, including spacing before `try`, `while` and `foreach` after local declarations. Record the skill, scope, sites checked and exceptions alongside the plan version, rule file, snapshot and outcome in `Implementation rule check` in the journal. If the formatting pass is missing or stale, repeat it and rerun affected checks before requesting approval. Add this field on resume if missing. Account for every saved ID in `Decisions and results`. Mark each applicable rule `verified`, `violated` or `unverified` with specific code or execution evidence. Explain any inapplicable rule or permitted exception. Group IDs only when they share the same evidence and verdict.

Return violations to Pudzian at stage 6. Resolve missing evidence at stage 7. If blocked, record what is missing and report the blocker. After corrections, rerun affected checks and verify compliance on the resulting snapshot. Publish the outcome as a stage 7 event. Only present the implementation for approval when every applicable rule is verified. This check belongs to the lead and consumes no review round.

## Approval before first review

After the [implementation rule check](#implementation-rule-check) passes, present the changed files, rule check outcome and test results for that snapshot. Include any limitations. Record the current plan version and tested snapshot as pending in `First review approval` in the journal. Mark stage 7 waiting and refresh the report. Ask in the task language, “Do you approve this implementation and agree to start the review by Małysz and Kopernik?” Offer options to approve and start review or request corrections using the normal question workflow.

Only explicit approval of the presented implementation and consent to start both reviews satisfy this checkpoint. Record both against the pending snapshot in `First review approval`, append the decision and snapshot to `Decisions and results`, and publish the decision as a stage 7 event. While the decision is pending, keep stage 8 pending and leave the rounds table untouched.

Record requested corrections in the journal and as a stage 7 decision. For corrections within the plan, return to stage 6 and have Pudzian make the changes and repeat the applicable checks. For changes that require new plan approval, return to stages 3–5. In either case, repeat the implementation rule check before requesting a new decision.

Immediately before reserving the first review round, compare the current snapshot with the approved one. If they match, mark stage 7 done and reserve the round for that snapshot. If the code changed or the match cannot be verified, repeat the affected checks and the implementation rule check before requesting approval of the resulting snapshot. Until the first round is reserved, restore the pending question or recorded approval on resume. Reconcile the saved snapshot and checks with the checkout before re-presenting a pending question or using a recorded approval. Before restoring a prompt or using approval, require a passing implementation rule check with formatting evidence for the same plan, rule file and snapshot. Repeat it if the evidence is missing or stale. Request approval if none is recorded for the verified snapshot.

Resume an existing reservation on its recorded snapshot. If that snapshot cannot be reviewed and no reviewer has been dispatched for the task, keep the reservation in the round count and apply the approval checkpoint to the replacement snapshot before reserving another round.

## Workflow

| Stage | Action and exit condition |
|---|---|
| 1. Requirements | Establish the goal, constraints, and acceptance criteria. Start analysis once the affected area is clear. Ask when competing interpretations would change its scope. |
| 2. Repository analysis | Delegate to Kubica using the [shared model rules](references/common.md#models-and-delegation) to trace behavior, dependencies, and tests. Read an obvious single file directly. |
| 3. Plan | Map requirements to changes and checks. When `GLOBAL-STARTUP-VERIFY` applies, identify the startup command and readiness signal. Inspect code again when evidence is missing. Apply the resolved test-design rule and pass the relevant project rules to the designer when used. |
| 4. Risks | Cover material failure modes, handling, and verification. Resolve routine technical choices independently. Raise choices that change product behavior, scope, or accepted risk. |
| 5. Approval | Present `Plan vN` in chat with requirements, sourced findings, and assumptions to correct. Wait for explicit approval of that plan. Apply feedback and present the next version for approval. |
| 6. Implementation | Delegate the approved scope using the implementation [model rules](references/common.md#models-and-delegation). Include the approved plan and its rule source in the implementation brief. Resolve technical details within scope. Return to stages 3–5 for changes to behavior, scope, acceptance criteria, accepted risk, or ongoing maintenance obligations. |
| 7. Testing | Follow the [verification steps](references/common.md#verification). Return implementation defects to stage 6. Run the [implementation rule check](#implementation-rule-check). Obtain [implementation approval and consent](#approval-before-first-review) before the first review. |
| 8–10. Review, fixes and completion | Follow the [shared review procedure](references/review.md#parallel-review) using the approved plan, rules and tested snapshot. |
