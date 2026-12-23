# Independent review

## Direct review entry

For either direct Review skill, start a new task on the [existing changes](existing-changes.md). The invocation authorizes both reviewers immediately. Keep all ten report rows. Mark 1–7 `skipped`, 8 `active`, and 9–10 `pending` for Review (with fixes) or `skipped` for Review (without fixes). Name the variant and scope in the localized title and goal. Publish the [startup report](report.md#generate-and-refresh) before dispatch. On resume restore the recorded stage and reservations instead of initializing them again. Keep stages 1–7 skipped even when running verification during fixes. Do not create a plan or request first-review approval.

## Parallel review

Allow three automatic review rounds per task across stages 8–10. One round covers both reviewers on one snapshot. In Development only, apply the [first-review approval checkpoint](../SKILL.md#approval-before-first-review) before the first reservation. Before dispatch, reserve the next round in the journal’s `Review rounds` table with its number, snapshot, and both assignments. Update that row as each result arrives. After interruption, finish missing assignments on the reserved snapshot in the same round. A different snapshot requires another round. Resuming the task, revising the plan, or moving to final cleanup carries the same count forward.

Check the remaining rounds before starting fixes that will require verification, dispatching another review, or changing code during final cleanup. A clean final snapshot can proceed to completion. When the allowance is exhausted and work still needs another round, publish the open items and mark the stage waiting. Ask whether to authorize one extra round, revise scope, or close with stated limitations. Record the choice in the journal and public events. Only explicit authorization adds a round, and it adds exactly one. A scope revision keeps the existing count. Record unresolved findings on closure.

On older tasks without a round table, reconstruct it from recorded assignments, snapshots and results. Clarify any ambiguity affecting the remaining allowance before dispatch.

Give Kopernik and Małysz the same criteria, diff, saved rules and available check results in separate read-only threads. Start both before waiting for either. Keep the reviewed changes stable and keep each reviewer's findings out of the other's brief. Record both assignments and the reviewed snapshot in the journal. Use the [shared snapshot identity](common.md#snapshot). Report who is still reviewing. After interruption, collect a missing result against that snapshot. If the current changes differ or the snapshot cannot be verified, apply the round limit before dispatching both reviewers on the current changes.

Publish findings as they arrive. After both reports arrive, compare their evidence. Merge duplicate findings, retain findings raised by only one reviewer, and resolve disagreements against the code, criteria, or a targeted check. Record the authors of each public finding in the report’s `Reviewers` column. Credit everyone who raised it, including both reviewers on a shared finding or clean round. Record the lead's decision and reason for each distinct issue. Carry each unverified rule into the journal and public review as an open verification item. A clean round requires both reviewers to complete their assessments with no outstanding findings or unverified rules. If the user closes with a documented limitation, retain the unverified outcome.

## Stage 8 decision

For **Review (without fixes)** allow only read-only inspection and local task records throughout. After reconciling the two reports, publish findings, impact, suggested remedies and unverified checks in chat and HTML. Leave unresolved issues open. Mark review done and stop, including when a major defect is found. Never dispatch fixes, change tests, run formatting or start verification rounds for corrections.

For **Development** and **Review (with fixes)** decide routine, in-scope corrections independently. In Review (with fixes), apply the [staged findings procedure](existing-changes.md#staged-findings) for issues confined to the index. Resolve missing evidence through [verification](common.md#verification) within the authorized scope and give both reviewers new evidence for reassessment under the same round limit. Keep the report on the current stage for direct Review. In Development return missing checks to stage 7.

Before dispatching fixes or cleanup, compare the checkout with the reviewed snapshot. If it changed, review the new snapshot under the round limit first. Pause before assigning or making any substantial change, even within scope. This includes a serious defect requiring extensive edits, a major redesign, a change to scope or behavior, or significant risk. Apply this checkpoint throughout fixes and cleanup, including repeat rounds.

1. Mark the current stage and finding `waiting`. Explain the defect, consequences, intended edits, affected components and risks in chat and HTML. Present concrete alternatives and their tradeoffs, including deferral with its consequences when viable. Recommend an option.
2. Record the pending choice and snapshot. Ask the user to select a solution and wait for an explicit decision. Record it in the journal and public events. On resume or changed inputs, reconcile the snapshot and restore or renew the decision before acting.
3. Apply only the chosen scope. If declined, leave the code unchanged for that issue and record the reason and remaining risk. In Development obtain a revised plan approval when required by [stage 6](../SKILL.md#workflow). Direct Review uses the explicit decision as its authorization.

## Stage 9 fixes

Check the remaining verification allowance before sending accepted fixes to Pudzian together. Include the current snapshot, decision, saved rules and recorded test scope. Apply the [verification steps](common.md#verification). Have both reviewers verify the delta in parallel and reconcile the results. Update each finding with the verified fix or the reason for skipping it. For direct Review, follow the [staged findings procedure](existing-changes.md#staged-findings) for issues that remain in the index. If a defect recurs, revisit the diagnosis. Repeat the stage 8 decision for other outstanding issues. Mark stage 9 skipped if no fixes were needed. Proceed to completion once findings, missing evidence and decisions are resolved or explicitly closed with stated limitations.

## Stage 10 completion

Run `$clean-code-separations` as the final editing step within the recorded scope of the task's code changes, including after a clean first review. Exclude Markdown from formatting. If cleanup would change code, first ensure a verification round is available. If it changes code, inspect the final diff, follow the [verification steps](common.md#verification) and have both reviewers verify the delta in parallel. Reconcile their results before completion. Record and report the outcome once the final changes satisfy the criteria. State remaining limitations and never claim a clean review with unresolved findings.
