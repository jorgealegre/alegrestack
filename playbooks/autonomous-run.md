# autonomous-run

Use when: the person sends you off to drive to a result without stopping.

You own the exit condition. Define done, then drive to it without stopping. Copy these steps into your task list.

1. State the exit condition as a checkable predicate before the first iteration (tests green, repro fixed, all N PRs merged, pixel-diff zero).
2. Pick the wake mechanism from what the host provides (a repeating or scheduled prompt, a watcher). An event to watch (CI, a merge, a ref advancing) gets a watcher subagent that wakes you on the event, with a long time-based heartbeat as fallback. No event gets a fixed-interval heartbeat sized to when the result is worth re-checking. Start each subagent as the agent type for its job (`$ALEGRESTACK/START.md`, Subagents).
3. In each iteration, make the smallest change the evidence justifies, verify it against the predicate, commit if it advanced, and discard changes that did not help. Revert a belt-and-suspenders change that "might help". Do not leave it to ride. Sequence the work per `$ALEGRESTACK/principles/sequence-verifiable-units.md`: verify each unit before the next, and do not batch checks at the end.
4. Mid-run discoveries that support the goal are yours. Address broken skills, related bugs, flaky verifiers, review noise, tooling failures, orphaned follow-ups, and fixable drift yourself, through `$ALEGRESTACK/START.md`. Put out-of-band fixes in their own PR. Do not park reversible work for the human, and do not stop to ask (`$ALEGRESTACK/principles/never-block-on-the-human.md`). Surface only irreversible actions, genuine product or preference calls no experiment can settle, or a real dead end. Keep the predicate as the main drive, and return to it after each side fix.
5. Checkpoint every iteration with `$ALEGRESTACK/skills/show-me-your-work/SKILL.md`: a row for what changed and whether the predicate moved.
6. Stop when the predicate is met. A plateau is not a stop. Keep going and pivot your approach to push past it. Surface a genuine dead end rather than spinning. Never relax the predicate to declare victory.

**Reply:** the exit condition, iterations run, what landed, what was discarded, and the final predicate state.

Adapted from PStack (Lauren Tan, MIT): skills/poteto-mode/playbooks/autonomous-run.md. See LICENSES/pstack.txt.
