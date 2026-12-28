---
name: husarz-fix
description: Delegate a requested change or diagnosis, select reasoning effort and verify project rules and clean code. Use for Husarz Fix or direct task execution without independent review.
metadata:
  version: "0.1.0"
---

# Husarz Fix

Use `husarz-fix` as the task mode. Follow the [shared instructions](../husarz-development/references/common.md). Work through the private journal and chat. Skip plan approval, review rounds and HTML reporting. Never dispatch Kopernik or Małysz, including on resume.

## Scope and delegation

1. Derive the target and acceptance criteria from the request. A clean checkout is valid. Capture the [starting snapshot](../husarz-development/references/common.md#snapshot) and preserve the index and unrelated edits. Use only [Start and resume](../husarz-development/references/existing-changes.md#start-and-resume) from the existing changes procedure. Keep the saved scope and rules on resume.
2. Always delegate. Choose the role, model and reasoning effort automatically for each assignment using the [shared model rules](../husarz-development/references/common.md#models-and-delegation). Record the selection and reason. Include the checkout, scope, user constraints, acceptance criteria, saved rules path and expected evidence in the brief.
3. Assign diagnosis-only requests to Kubica. For changes, start with Kubica only when the cause, dependencies or tests need tracing. Delegate implementation, tests and corrections to Pudzian with any discovery results. The request authorizes in-scope edits. Resolve material ambiguities before acting.

## Verify the result

1. Apply the [clean code checks](../husarz-development/references/common.md#clean-code-checks) to the affected code. For diagnosis only, report findings without editing or formatting. For changes, have Pudzian correct in-scope issues and apply [$clean-code-separations](../clean-code-separations/SKILL.md) as the last edit to eligible code changed by this task.
2. Follow the [shared verification steps](../husarz-development/references/common.md#verification) on the final changes. As lead, compare the result with the request and every applicable saved rule. Record each rule ID as `verified`, `violated` or `unverified` with evidence or the missing check.
3. Return defects in the implementation to Pudzian and repeat affected checks, including clean code and rule verification. Report the result, checks, unresolved violations and verification gaps in chat.
