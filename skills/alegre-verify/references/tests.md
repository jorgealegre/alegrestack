# Automated tests

- Read the project's test guide, CI commands, and nearest existing tests. Start with the focused check, then run the relevant suite and any project-required gates. Record the test selector, count, and skipped cases when they matter to the claim. Confirm the filter exercised the intended cases.
- Match the test boundary to the claim. A unit test suits a pure rule. Integration checks suit an API, storage, or worker contract. A user journey needs its usual entry point and observable result. Use an existing fixture and the real dependency at the boundary that changed. Control unrelated dependencies where that makes the behavior repeatable.
- For a regression, try the same case with the affected version or reproduce it through the real entry point. Verify that it fails with the reported symptom and succeeds on the fix. Where a new check is warranted, assert the business outcome and meaningful side effects. Keep time, IDs, and data deterministic and wait for conditions the app exposes.
- Watch how long the tests take. The project's whole battery is one command that starts its suites at once and records each run: the wall clock, each suite's time and its slowest tests, kept where the next session can read them. Compare a run with the usual time on the same machine and power; look at a suite that became markedly slower before calling the work done, and give the battery's time with the result. A speed-up never removes a test, lowers coverage or swaps the test tooling without the owner's yes.
- See every new test red once. A bug's test fails on the unfixed code with the bug's own symptom. Any other new test fails on a fault you plant in the code it guards. Plant the fault in a scratch copy, or undo it from a saved copy; never undo it by checking out the file. Quote the red line in the hand-back.
- Run a new test file several whole times before the PR, to catch a flaky test. The project's `ALEGRESTACK.md` names how many.
- A check that runs in CI names what differs there: the clock's time zone, the number of CPUs, network access.
- A script that decides from tool output (rerun, record again, retry or ask) maps every input to an action, "unknown" and "cannot read it" included.
- If a rerun changes the outcome, preserve the first failure and note the differing conditions. Check isolation, timing, or a missing dependency before interpreting the successful rerun. Use a more direct check if a mocked or skipped path leaves acceptance unproven.

**Example.** For a rounding bug in persisted invoice totals, check the boundary input in the existing money tests, then exercise the normal invoice creation path and read the stored total through the app's reader. Reproduce the wrong value on the affected version using the same fixture when feasible.

For a cutover, an offline client or cross-device account sharing, use the [sync and data parity procedure](sync.md).
