# bug-fix

Use when: something that worked is broken, or behavior is wrong. This is the most frequent task type. `$ALEGRESTACK/skills/diagnosing-bugs/SKILL.md` also uses this playbook.

You own this task. Plan, review, verify. Delegate investigation and the fix to subagents, and stay in the lead. Start each subagent as the agent type for its job (`$ALEGRESTACK/START.md`, Subagents).

Be scientific. Every shipped line traces to runtime evidence. Belt-and-suspenders that "might help" is a hypothesis, not a fix. It does not ship. When evidence refutes a hypothesis, revert what it motivated. The smallest change the evidence justifies ships, nothing more. Apply `$ALEGRESTACK/principles/fix-root-causes.md` throughout. Copy these steps into your task list.

1. Check the project's tracker for an existing report, owner, or fix before you file or start a new bug.
2. Reproduce it yourself on the matching surface (`$ALEGRESTACK/skills/alegre-verify/SKILL.md`), even when a debug or instrumentation protocol says to ask the user to reproduce. Ask the user only with a stated, specific reason the verification surface cannot reach the target, and only after you drive it as far as it goes. Reproduce on the affected version, and keep a small failing input or flow. If it will not reproduce directly, synthesize the trigger, tighten conditions, or instrument until it fires.
3. Binary-search the cause. Form the candidate hypotheses, then rule them out until one survives. Seed them with a trace of the affected subsystem and `$ALEGRESTACK/skills/why/SKILL.md` for regression history. Each pass, take the split that cuts the most remaining problem space, get runtime evidence, and eliminate. Test each proposed cause against a competing explanation. When program state is unclear, add instrumentation or logging and read it as the code runs. Do not guess. Drive a long or stubborn hunt with the host's repeat mechanism. Confirm the surviving *mechanism* with runtime evidence before step 4's `architect` or an `interrogate` fan-out. If independent attempts fail at the same gate, apply `$ALEGRESTACK/principles/attack-the-premise.md` before a third try.
4. Plan the fix. If it crosses a function boundary, run `$ALEGRESTACK/skills/architect/SKILL.md` first. Delegate implementation to a subagent with a specific scope.
5. Verify on the same surface. The original repro now passes. "Inconclusive" or wrong-surface is not a pass. Flag it. Unit tests show branch behavior, not bug absence.
6. Stage the commits so the failing repro lands before the fix in git history. See `$ALEGRESTACK/skills/tdd/SKILL.md` for the failing-test-first cadence when the bug has a cheap local test path. Skip it when the test would be expensive, integration-heavy, or unclear. This is `$ALEGRESTACK/principles/sequence-verifiable-units.md` in its canonical form: the failing test first and the fix on top.
7. Run `$ALEGRESTACK/playbooks/opening-a-pr.md`.

**Reply:** what was broken, root cause, fix, how you verified. Paste the failing-then-passing repro output verbatim.

Adapted from PStack (Lauren Tan, MIT): skills/poteto-mode/playbooks/bug-fix.md. See LICENSES/pstack.txt.
