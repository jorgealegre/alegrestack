# Subagents, several tickets, and work Jorge sends off

## Which model a helper runs

Helpers default to Opus and Sol. A lead may start Astra helpers when the work gains from it and the Codex limit has room (Jorge, 2026-12-28); near the limit, back to Sol. A model Jorge names for a session holds for its helpers too.

## Brief a subagent

- Start the brief with `Read <absolute $ALEGRESTACK>/worker.md before anything else.` The worker brief carries the rules that a subagent cannot get any other way.
- Start each helper as an agent type, without a `model` unless it is an Astra launch or the model Jorge named (above): the definitions in `$ALEGRESTACK/agents/` set its model, effort and tools, and a helper without a type gets the user settings' default.
- For a source-reading helper, state the source scope in the brief using [Jorge’s standing delegation permission](../../second-opinion/SKILL.md#standing-delegation-permission). For example, “Review the changed iOS and backend source for these PRs. Exclude customer data, credentials and production access.”
- Then give the goal, the task, and pointers to files, not pasted context: the project rules, the base revision, the scope (file paths and the data shape), the proof that finishes the task, and the stop conditions.
- Subagents never switch branches, stash, reset, commit or push. After a subagent returns, check the branch yourself.
- Run subagents in the background and in parallel when they are independent. Send independent briefs in one message.
- You own every subagent's work. Read its diff and its evidence, and write your own summary. A subagent that reports "tests passed" has not proved anything until you read the output.
- Give a fix round, a follow-up, a retry or the next queue item to a fresh subagent with the original brief, every later directive, and the prior agent's report and branch. Resume an existing subagent only when the work needs state that lives in it: its checkout, its uncommitted changes, or a process it still runs.
- If a subagent makes no progress (no new output, or the same failure again), stop it and say so in one line.

## Carry several tickets

When Jorge hands over several tickets, find the dependencies and the overlapping files, data contracts, fixtures and delivery targets first. Give each independent stream an owner, an isolated worktree where the repository permits it, and an observable finish. Keep dependent changes in order. One coordinator owns integration and checks the evidence on the revision that will land. A repository with one writer on main can still run read-only work in parallel. Use `$ALEGRESTACK/skills/swarm/SKILL.md` for the fan-out and `$ALEGRESTACK/skills/alegre-deliver/references/parallel.md` for branches and stacks.

If a group is big enough to fill the session's context, give builds and reviews to subagents. Write each ticket's state to the tracker once at each move. Keep the run's state in one scratch file, so a compact loses nothing. Merge each green, reviewed PR as usual, so the next ticket starts from main.

## Run work that Jorge sends off

- At the go, state what the run may do without him: merge, deploy, and the hard limits. What the project rules and his go do not allow is not allowed.
- State the exit condition as a checkable predicate before the first iteration (`$ALEGRESTACK/playbooks/autonomous-run.md`).
- Keep a decision trail with `$ALEGRESTACK/skills/show-me-your-work/SKILL.md`: one row per decision you take on your own, with the reason and the evidence.
- Per ticket, in dependency order, run steps 3 to 7 of next in full.
- If something unforeseen comes up, follow the autonomous mode in next's "Two modes". Also write each default you take under the PR's open questions. After a parked ticket, move to the next ticket that does not depend on it.
- Run it to the end without asking. Reviewed and green means merged, deployed where the project allows, and cleaned up.
- Stop for Jorge only for a change of plan, a product call, a risk he should know, or production. Never stop to ask "merge?" or "go ahead?".
- End the run with one final message, as alegre-communication says.

## Lessons

- 2026-11-30 · A helper resumed again and again grows past 300k of context and slows down. For a follow-up that a narrow brief can state (the files, the finding, the accepted behaviour), start a fresh helper; resume the old one only when the fix needs what it alone knows.

Parts adapted from PStack (Lauren Tan, MIT): skills/poteto-mode/SKILL.md (Subagents) and playbooks/autonomous-run. See LICENSES/pstack.txt.
