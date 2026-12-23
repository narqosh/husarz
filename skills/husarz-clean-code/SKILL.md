---
name: husarz-clean-code
description: Check existing code against project conventions and propose structural cleanup. Use to reorganize models, responsibilities, dependencies and formatting after explicit approval, without independent review or HTML.
metadata:
  version: "0.1.0"
---

# Clean code

Use `husarz-clean-code` as the task mode. Read and follow the [shared instructions](../husarz-development/references/common.md) and [existing changes procedure](../husarz-development/references/existing-changes.md). Use the private journal and chat throughout. Never run the report generator or dispatch reviewers, including on resume.

## Analyze before editing

1. Give Kubica the selected rules and scope for read-only analysis. Inspect necessary references, direct consumers, project configuration and nearby examples. Trace behavior and existing tests before proposing moves. For broad requests work in batches and track coverage.
2. Compare the code to each applicable rule. Look for misplaced models, mixed responsibilities, naming, dependencies, redundant logic, missing separations and formatting. Identify affected imports, project entries, registrations and tests. Respect project overrides and exclusions. Distinguish required corrections from preferences. Keep unrelated defects separate.
3. Save the findings and proposal in the task language as `analysis-v1.md` in the task directory before presenting them. Include scope, rule IDs, file and symbol evidence, proposed code changes and [unit test changes](../husarz-development/references/common.md#verification), risks, verification and anything unverified. For moves, name the source and destination. Report staged-only findings even when the worktree already follows the rule. Record the analysis version, rule source, snapshot and decision status in the journal. Show the saved analysis in chat. If no cleanup is proposed, report the findings and finish.

## Approve and apply

Ask whether to apply the proposed changes, revise them or leave the code unchanged. Wait for explicit approval of that analysis. On refusal, record the decision and stop. Save revisions as the next numbered analysis and repeat the decision. On resume restore the current analysis and decision. Reconcile any partially applied edits with the journal before continuing. Never repeat an applied move or treat unrelated edits as approved. Recheck the snapshot before editing. If inputs changed, refresh affected findings and obtain approval for the revised proposal.

Give Pudzian the approved analysis and rule source. Apply only the agreed structural corrections, updating the necessary references together. Preserve behavior, public contracts, comments and user edits. Return to analysis for new scope, risks or behavior changes. Use [$clean-code-separations](../clean-code-separations/SKILL.md) for final whitespace edits within the approved scope.

Verify the resulting diff against the saved analysis and applicable rules. Trace moved references and follow the [shared verification steps](../husarz-development/references/common.md#verification). Correct in-scope regressions and repeat affected checks. Handle any remaining [staged findings](../husarz-development/references/existing-changes.md#staged-findings). Record the result in the journal. Summarize changes, checks, remaining deviations and any unverified behavior in chat.
