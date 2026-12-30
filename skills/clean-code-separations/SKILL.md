---
name: clean-code-separations
description: Improve the readability of compressed code through formatting, line breaks, and spacing between logical steps. Edit the current Git changes by default. Review the entire application only on explicit request. Use for layout and spacing while preserving behavior.
metadata:
  version: "1.1.0"
---

# Clean code (separations)

Read the project instructions, formatter settings and existing changes first. Apply improvements directly to files. Leave readable code as it stands.

In Husarz, use the saved layout and line length rules, including project overrides. If a rule is disabled, leave that choice to the project. Apply only whitespace changes within the assigned scope.

## Scope

- Inspect `git status --short`, `git diff` and `git diff --cached`. Include staged, unstaged and new nonignored files. For tracked files, format the changed portions and the minimum surrounding context needed for a coherent statement, block or method.
- Check new files in full. Skip deleted files. A rename or move alone does not make the entire file new.
- Respect an explicit diff, commit, PR, file or directory scope. Do not compare the entire branch against the default branch by default. With no current changes, report that. Outside Git, request a scope unless one was provided.
- Review the entire application only when explicitly asked. In that case cover production and test modules in batches and track what was reviewed.
- Exclude generated files, dependencies, vendored code, migrations, lockfiles, binaries, build outputs, Markdown and its embedded code. Respect project and formatter exclusions. Read Markdown when needed for context.

## Formatting

- Always leave exactly one blank line before a `try` block, `while` loop or `foreach` loop when it follows another statement in the same block. A local declaration counts, including a collection initialized immediately before the loop. When it is the first statement, start on the next line after `{`. Keep any introductory comment directly above the statement it describes.
- Separate preparation, validation, I/O, processing and return steps where a blank line makes the flow easier to follow. Keep related operations together.
- Format analogous statements consistently across a method. When wrapping a long call or declaration, put each argument or parameter on its own line. Break long conditions and fluent chains at natural boundaries. Keep short calls together when readable.
- In positional C# records, start the first parameter on the line after the opening parenthesis. Put each parameter on its own indented line, even when the declaration fits on one line. Keep attributes with their parameters.
- Expand crowded blocks and leave space between methods and class sections. For standalone work, aim for 100 characters and check lines over 120 for a natural break. Preserve literals, URLs and comments when wrapping would change their content.
- Preserve names, order, behavior, API, error handling, UI and comment text. Limit edits to whitespace. Leave a fragment alone if safe formatting would require another token, parentheses or braces.
- Account for significant whitespace, indentation, automatic semicolon insertion, line continuation, directives, end-of-line comments, multiline strings, JSX and template whitespace.
- Follow project conventions. Keep existing configuration, imports and unrelated files intact. Inspect layout manually even when a formatter is available.

## Verification

After the last edit and formatter pass, inspect each in-scope `try`, `while` and `foreach` separately. Include unchanged loops immediately after changed declarations. Check the line before the statement or its introductory comment. Exclude the trailing `while` of a `do … while` statement. Fix spacing and repeat the check. Report the number of sites checked and any remaining exceptions.

```csharp
var entries = new List<LokiLogEntry>();

foreach (var entry in sample.Entries)
{
    entries.Add(entry);
}
```

Preserve prior user edits. Reread files changed during the task. Avoid staging, resetting or committing. Compare with the starting diff and check for lost comments, behavior changes and edits outside scope. A whitespace-ignoring diff alone cannot establish equivalence.

Run the available formatting check for the affected scope and build affected projects. Run tests if execution may have changed or project instructions require them. Correct any behavior change introduced by your own edits. Keep pre-existing failures separate and avoid writing tests solely for formatting.

Report the scope covered, meaningful formatting changes, verification results and any relevant skips or unresolved checks.
