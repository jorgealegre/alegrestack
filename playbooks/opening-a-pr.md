# opening-a-pr

Use when: you finish any other playbook and open a pull request. Every other playbook ends here.

Copy these steps into your task list.

1. Work from a git worktree off trunk, and keep unrelated work out of it.
2. Rebase into small, landable commits.
3. Strip the slop from the diff before you commit: restatement comments, needless defensive checks, casts that bypass a type contract (`$ALEGRESTACK/skills/no-comments/SKILL.md`, `$ALEGRESTACK/skills/unslop/SKILL.md` for prose).
4. Write the title by the rule in `$ALEGRESTACK/skills/alegre-deliver/SKILL.md` section 3: the project's title rule, else a plain sentence that says what changed for the product, with the ticket at the end.
5. Write the body as a one-minute briefing under 40 lines, with the headings in that same section, in order, dropping empty ones. Put long evidence in a linked file. Link the ticket and state the user outcome and the proof.
6. Stack follow-ups by base branch.
7. Open the PR ready, not draft, with the session's pull-request tool when it has one, else `gh pr create` without `--draft`.
8. Opening a PR does not start a babysit. For landing, see `$ALEGRESTACK/skills/alegre-deliver/SKILL.md`.

Adapted from PStack (Lauren Tan, MIT): skills/poteto-mode/playbooks/opening-a-pr.md. See LICENSES/pstack.txt.
