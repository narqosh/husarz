# Plain English

Prefer common verbs such as “use”, “set”, “check” and “run”. Keep the exact technical term when a simpler word would change the meaning. Use the spelling and terminology of the existing document.

## Make the sentence easy to parse

- Give the actor a verb. “The worker retries the request” identifies who retries. “Retry the request” assigns that action to the reader.
- Unpack long noun groups. Replace “client connection retry interval configuration” with “how long the client waits between connection attempts”.
- Keep articles and connecting words. “Run the command in the project directory” reads naturally. Short labels can omit articles.
- Keep modifiers close to their targets. “Only administrators can export logs” limits the role. “Administrators can export only logs” limits the data.
- Use “must” for requirements, “can” for capabilities and “might” for uncertain outcomes. Preserve the exact meaning of normative terms in protocols and specifications.
- Replace idioms with literal actions. “Start the server” is easier to translate than “spin up the server”.

## Write for a README reader

Use sentence case and short topic names such as “Manual analysis”, “Configuration” and “Tests”. Prefer “The dashboard shows the result” to “You can see the result in the dashboard”.

| Draft | Revision |
|---|---|
| In order to get started, you first need to make sure that Git is installed. | Setup requires Git. |
| The application provides the ability to perform a CSV export of selected rows. | The application exports selected rows to CSV. |
| If the upload fails, it will retry twice. | If the upload fails, the client tries twice more. |

Confirm the actor and retry count before using the last revision. Two retries mean three attempts including the first one.
