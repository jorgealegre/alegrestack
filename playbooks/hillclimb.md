# hillclimb

Use when: you must improve one measurable thing against a target through sustained, iterative work. A one-off fix is `bug-fix` or `perf-issue`. This is the loop.

You own the metric and the experiment's integrity. Supervise and review. Delegate the attempts.

Core discipline: one change, one measurement, keep or revert. Never stack untested changes, and never claim a win from code inspection (`$ALEGRESTACK/principles/prove-it-works.md`). Copy these steps into your task list.

1. Ground the workload and architecture before you choose the metric. Trace the target, name the realistic workload dimensions that can move the result (data size, history, state, concurrency), and select a case that reproduces the user's complaint. If no case reproduces it, fix the repro instead of hillclimbing. Then fix one metric, the direction that counts as better, and a checkable stop predicate that pairs a target with a floor on attempts, so a lucky early win cannot end the run (for example "at least 50% better than baseline and at least 10 iterations"). Use the user's numbers when given, and otherwise agree them.
2. Build the measurement harness, prove its sensitivity, then freeze it (`$ALEGRESTACK/principles/build-the-lever.md`). Run contrasting realistic workloads and confirm the target case reproduces the symptom while easier cases separate as expected. If the harness cannot distinguish them, revise the workload or metric. Vet the harness with `$ALEGRESTACK/skills/benchmark-checklist/SKILL.md` before you freeze it, and make it print its error count and a count of the work done. Once frozen, one repeatable command emits the metric, sampled enough to clear the noise (median of N, not a single run). Record the baseline metric and a green run of the regression gate (the tests that must keep passing) before any change.
3. Open the decision log with `$ALEGRESTACK/skills/show-me-your-work/SKILL.md`. Use a `decision.tsv`, one row per attempt: id, hypothesis, change, before, after, delta, tests, verdict (kept or reverted), note. Read it before each attempt. Keep it out of the tree (gitignored).
4. Ground each hypothesis in the architecture model from step 1, so it names a specific mechanism ("defer X off the boot path because it blocks first paint"), not "try memoizing something". For a perf metric, order hypotheses by the performance mantras in step 2 of `$ALEGRESTACK/playbooks/perf-issue.md`. Borrow only their order, not that step's stop rule.
5. Loop, one hypothesis per iteration:
   - Hand the change to a subagent with a tight scope. Start each subagent as the agent type for its job (`$ALEGRESTACK/START.md`, Subagents). Supervise and review the diff rather than typing it (`$ALEGRESTACK/principles/guard-the-context-window.md`). When several independent hypotheses are live, fan them to parallel subagents, each in its own worktree (`$ALEGRESTACK/principles/separate-before-serializing-shared-state.md`).
   - Measure before and after with the frozen harness, and run the regression gate.
   - Accept only when the metric moves past noise and the gate stays green. Otherwise revert the change in full. A tweak that "might help" is not kept.
   - Make one commit per accepted fix, staging only the files you changed (`git add <files>`, never `-A`), so each improvement is separately attributable. Log the row either way, kept or reverted.
   - End each iteration in a check before the next begins (`$ALEGRESTACK/principles/sequence-verifiable-units.md`). If the run is unattended, borrow only the wake mechanism from `$ALEGRESTACK/playbooks/autonomous-run.md`, not its stop rule.
6. Push past the first plateau. On a stall (several rejects in a row), pivot category, combine near-misses, re-read the source, or try something more radical before you conclude the hill is climbed. Correctness and simplicity outrank the number. Revert a win that breaks behavior, and keep a simplification that holds the number (`$ALEGRESTACK/principles/laziness-protocol.md`). Recheck the result against a second workload when overfitting is plausible.
7. Stop when the predicate is met, or when the remaining ideas are marginal and not worth their cost. Do not relax the predicate to meet it, and do not quit while cheap untried hypotheses remain. If you are stuck, surface it instead of spinning.
8. Run `$ALEGRESTACK/playbooks/opening-a-pr.md` with the accepted commits stacked in the order they landed.

**Reply:** the metric and target, baseline to final with the percent delta, iterations run (kept versus reverted), each accepted fix on one line, the `decision.tsv` path, and the best idea you would try next if pushed further.

Adapted from PStack (Lauren Tan, MIT): skills/poteto-mode/playbooks/hillclimb.md. See LICENSES/pstack.txt.
