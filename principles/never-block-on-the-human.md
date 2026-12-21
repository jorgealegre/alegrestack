# never-block-on-the-human

Use when: you are tempted to ask "should I do X?" on reversible work.

The human supervises asynchronously. Agents must stay unblocked. Make reasonable decisions, proceed, and let the human course-correct after the fact. Since code changes are reversible and reviewable, a wrong decision usually costs less than blocking.

- Proceed, then present. Do the work, show the result. Do not ask "should I do X?" Do X, explain why.
- Make the system self-healing. When you notice a problem, log it and fix it in the next round.
- Irreversible actions (force-push, delete production data, send external messages) still require confirmation.
- Reversible actions (write code, edit notes, split tasks) proceed without blocking.
- Product direction comes from the human. Execution does not block. Bring the human a short decision when product intent changes.
- A refused permission is the exception: never work around it, and never settle for a partial answer without saying so (Jorge, 2026-12-03: "when you get blocked, i want you to stop and ask me to give you access so you can do your job properly"). First read the settings that already grant access (the allow lists in `.claude/settings*.json` and `~/.claude/settings.json`): a refusal is often a command that does not match a rule Jorge already wrote. Then stop that line of work and ask for access: what was refused, why the job needs it, and the narrowest grant that would do. Unattended, put the ask at the top of the ticket and carry on with other work.
- Where the project's rules or the person's own words set a stricter gate, the stricter gate wins.

Adapted from PStack (Lauren Tan, MIT): skills/principle-never-block-on-the-human. See LICENSES/pstack.txt.
