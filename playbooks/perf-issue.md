# perf-issue

Use when: something is slow, or a performance claim needs a fix tied to a number. For sustained improvement against a metric, use `hillclimb` instead.

You own the measurement story. Plan, review, verify the numbers. Tie every fix to a measurement, and do not read source instead of measuring. Copy these steps into your task list.

1. Fix a representative workload, the resource limits, the environment, and a correctness check. Capture a baseline trace on the matching surface (`$ALEGRESTACK/skills/alegre-verify/SKILL.md`), with a warm-up policy and a run count. Measure the limiting resource, and confirm the amount of useful work completed. Vet the baseline, and each later number, with `$ALEGRESTACK/skills/benchmark-checklist/SKILL.md` and `$ALEGRESTACK/principles/explain-the-number.md`. Report the variation and any failures.
2. Trace the code to ground hypotheses. Do not claim a performance ceiling without running it first. Try the performance mantras in order, cheapest first:
   1. Don't do it. Stop work whose result nothing uses, rather than cheapening it.
   2. Do it, but don't do it again.
   3. Do it less.
   4. Do it later.
   5. Do it when they're not looking.
   6. Do it concurrently.
   7. Do it cheaper.

   When an earlier mantra meets the target, stop.
3. Plan the fix from the trace. If it crosses a function boundary, run `$ALEGRESTACK/skills/architect/SKILL.md` first. Delegate implementation to a subagent. Start each subagent as the agent type for its job (`$ALEGRESTACK/START.md`, Subagents). Review the diff. Capture a post-fix trace. Apply `$ALEGRESTACK/principles/sequence-verifiable-units.md`: verify each attempt before you try the next.
4. Parse and compare the artifacts (JSON to sqlite, diff). "Inconclusive" or wrong-surface is not a pass. Flag it. Repeat the same workload, and recheck against a second workload when overfitting is plausible.
5. Cite the measurement in the PR.
6. Run `$ALEGRESTACK/playbooks/opening-a-pr.md`.

For sustained improvement against a metric rather than a one-off fix, use `$ALEGRESTACK/playbooks/hillclimb.md`.

**Reply:** the baseline number, the post-fix number, the delta, and the artifact path.

Adapted from PStack (Lauren Tan, MIT): skills/poteto-mode/playbooks/perf-issue.md. See LICENSES/pstack.txt.
