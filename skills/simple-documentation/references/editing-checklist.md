# Editing checklist

Run a separate pass after drafting. Fix issues in the requested scope. For a review, report findings without changing the document.

## Check the facts

- Compare behavior with the target version's code, configuration, tests and supplied requirements. Treat a sample value as an example until the source confirms it is the default.
- Check commands, option names, paths, permissions, UI labels, quoted errors and links. Verify units, ranges, boundary conditions and retry counts. Distinguish total attempts from retries.
- Trace each example from input to output. When safe and feasible, run local examples in an isolated setting. Otherwise check them against the source. Never claim a command ran without observing the result.
- Distinguish what the system guarantees from what usually happens. If the evidence conflicts, identify the exact disputed fact and its impact. Ask a focused question only if the answer changes the task and available sources cannot resolve it.

## Read as the intended audience

- In a README, are Basic information and Links the first two sections, in that order and in the document's language? Does Configuration come last when present? Check link targets and make sure prerequisites are visible before dependent steps.
- Check that the README is self-contained and that no sections were moved to companion files. Check for migration references in the text, examples, configuration tables and troubleshooting.
- Can readers find their task, starting point and prerequisites without reading unrelated material?
- Does each step say who acts, what to do and how to recognize the result? Are warnings visible before the risky step?
- For a full README, match each main mode to its example. Can readers tell which inputs are needed, what changes and how to confirm success?
- Does every full README or workflow guide include a simple Mermaid flowchart? Check that every process diagram uses `flowchart` in a fenced `mermaid` block. Check each step against the implementation and follow the arrows from the trigger to a visible success. Verify rendering where supported. Check that failures and retries appear in a separate section.
- Trace a decision or interruption in each important workflow. Can readers distinguish pending work from completion and tell who acts next?
- For each documented failure, can readers check the cause, recover safely and verify the result?
- Check that relevant project visuals were considered. Verify image paths, alt text and agreement with the current workflow.
- Does each heading help locate information? Check list order, table alignment, code fences, relative links and anchors after edits.

## Edit the language

- In a README, check headings, steps and troubleshooting for unnecessary commands or second-person phrasing. Prefer short topic names and concrete descriptions. Keep direct instructions where they improve clarity or safety.
- Remove introductions that delay the answer, unsupported praise and repeated conclusions. Replace abstract wording with a concrete action or effect.
- Read difficult sentences aloud. Resolve ambiguous pronouns and stacked nouns. Keep the same term for the same concept.
- Compare the final text with the original. Check that shortening preserved obligations, choices, exceptions, negative statements, numbers and units. Restore any missing detail.
- Check the document language and local conventions. Leave literal technical strings intact. Keep editing notes and unverified assumptions out of the finished instructions.
