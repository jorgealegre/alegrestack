# authoring-a-skill

Use when: you author or change a skill, a rule, or an agent instruction file.

You own the skill's voice. Copy these steps into your task list.

1. Write or change the skill with the host's skill-authoring support, or by hand to the stack's frontmatter rules (`name` equal to the folder name, one-sentence `description`).
2. Identify the real decision or mistake the change addresses, and check it on a relevant example. Write the rule and its reason in general terms. Never name the project, client, person, ticket or incident where it was found, in the file or in the commit message (Jorge, 2026-12-18). In the stack this is also its privacy rule: `$ALEGRESTACK/AGENTS.md`, "This repository is public".
3. Validate the skill: the frontmatter has `name` and `description`, every referenced file exists, and every cross-skill link resolves (run the stack's check, `checks/workflow.py`, when it exists).
4. Write test cases if the change is structural. Skip them if the change is subjective. To compare variants, use `$ALEGRESTACK/playbooks/eval.md`.
5. Run `$ALEGRESTACK/playbooks/opening-a-pr.md`, or the project's route for a configuration change.

When in doubt, delete. Keep only prose that changes a decision. Tell the reader to do the thing and skip the reason. Explain only when the rule is confusing without one. Match the tone to the scope. Point at structural sources (types, READMEs, config) per `$ALEGRESTACK/principles/encode-lessons-in-structure.md`. Delegate to other skills by path. Do not restate them. A workflow you keep hitting that is not captured is a candidate for a new skill.

**Reply:** a summary of the skill, the key design decisions, and the validation notes.

Adapted from PStack (Lauren Tan, MIT): skills/poteto-mode/playbooks/authoring-a-skill.md. See LICENSES/pstack.txt.
