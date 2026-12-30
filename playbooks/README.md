# Playbooks

Each task matches one playbook in this folder. Its steps go into the task list before the work starts (`$ALEGRESTACK/START.md`, "The host and the machine"). Large, cross-cutting or unattended work that no playbook fits goes to `$ALEGRESTACK/skills/figure-it-out/SKILL.md`.

- `investigation`: a question answered with citations.
- `bug-fix`: wrong behavior to correct.
- `perf-issue`: slow or heavy, fixed against a measurement.
- `hillclimb`: one metric pushed to a target.
- `runtime-forensics`: a live process misbehaves now.
- `trace-forensics`: a capture already exists to read.
- `feature`: new behavior.
- `refactoring`: new structure, same behavior.
- `$ALEGRESTACK/skills/product-blueprint/SKILL.md`, a skill and not a playbook: a whole product goes from an idea to a finished design that another agent can build.
- `design`: what people see or do is new, redesigned or changed.
- `prototype`: a throwaway build to pick a design.
- `visual-parity`: a migration that must match pixels.
- `authoring-a-skill`: a skill or rule is written or changed.
- `eval`: a blind comparison of models, prompts or skills.
- `babysit`: open PRs driven to merge-ready.
- `bugbot-triage`: bot review comments, one by one.
- `shipping`: verified PRs landed in order.
- `autonomous-run`: work that runs to a done condition alone.
- `autopilot-stack`: stacked PRs carried to verified, not merged.
- `session-pickup`: resuming another session's work.
- `pause-safely`: a clean stop with a checkpoint.
- `multi-phase-plan`: a plan that spans several PRs.
- `worktree-cleanup`: old worktrees and simulators.
- `stack-health`: the weekly audit of how the stack was used.
- `opening-a-pr`: the end of every code playbook.
