---
name: diagnosing-bugs
description: Diagnose and fix a hard bug or a performance regression with a tight red-capable feedback loop before any theory, ranked falsifiable hypotheses, tagged instrumentation, a root-cause fix and a regression test; use when something is broken, throwing, failing or slow and the cause is not obvious at first look.
disable-model-invocation: true
---

# Diagnosing bugs

A discipline for hard bugs. Skip a phase only with a stated reason. For a question that wants an answer in one message, answer it directly. Use this skill when the cause is not obvious at first look, for a flaky failure, or for a regression between two known-good states.

## Your role

You own this task. Plan, review and verify. Send investigation and the fix to subagents, and stay the lead (`$ALEGRESTACK/START.md`, Subagents).

Be scientific. Every shipped line traces to runtime evidence. A belt-and-braces change that "might help" is a hypothesis, not a fix, and it does not ship. When evidence refutes a hypothesis, revert what that hypothesis motivated. Ship the smallest change that the evidence justifies, and nothing more.

## Before you start

- Search the project's tracker and the open PRs for the same symptom. If an owner or a fix already exists, join it instead of starting a new one.
- Read the project's glossary and decision records for the area, if they exist.
- **Redact every secret.** This skill shows commands, outputs and captured artifacts. Write `<REDACTED>` in place of each secret. Build loops that read credentials from environment variables, so the credential stays in the environment and out of what you show. Captured artifacts carry auth headers and personal data: quote only the lines that carry the signal. If the redacted output is not enough to diagnose the bug, say so and ask.

## Phase 1: Build a feedback loop

This is the skill. Everything after it is mechanical. With a tight pass or fail signal that goes red on this bug, you will find the cause: bisection, hypothesis testing and instrumentation all consume that signal. Without one, no amount of reading code will save you.

Spend most of the effort here. Be aggressive, be creative, and do not give up.

Reproduce the bug yourself, on the surface where it happens (`$ALEGRESTACK/skills/alegre-verify/SKILL.md` names the surfaces and how to drive them). Do this even when a debug protocol says to ask the person to reproduce it. Ask a person only with a stated, specific reason that your tools cannot reach the target, and only after you drove it as far as it goes. If the bug does not reproduce directly, synthesize the trigger, tighten the conditions, or instrument until it fires.

### Ways to build a loop, roughly in this order

1. A **failing test** at whatever seam reaches the bug: unit, integration or end to end.
2. A **curl or HTTP script** against a running local server.
3. A **CLI call** with a fixture input, with its output diffed against a known-good snapshot.
4. A **headless browser or UI automation script** that drives the screen and asserts on what it shows, the console or the network.
5. A **replayed capture**: save a real request, payload or event log to disk, and replay it through the code path in isolation.
6. A **throwaway harness**: start a minimal part of the system (one service, stubbed dependencies) that runs the bug's code path with one function call.
7. A **property or fuzz loop**: if the bug is "sometimes the output is wrong", run 1,000 random inputs and look for the failure.
8. A **bisection harness**: if the bug appeared between two known states (a commit, a dataset, a version), automate "start at state X, check, repeat" so that `git bisect run` can drive it.
9. A **differential loop**: run the same input through the old and the new version (or two configs) and diff the outputs.
10. A **human-in-the-loop script**, as a last resort. If a person must tap or click, drive them with `scripts/hitl-loop.template.sh` so the loop stays structured. Their answers come back as `KEY=VALUE` lines. Capture observations with it. Leave signing in to the person as a `step`.

### Tighten the loop

Treat the loop as a product. Once you have a loop, tighten it:

- Make it faster: cache the setup, skip unrelated start-up work, narrow the test scope.
- Make the signal sharper: assert on the exact symptom, not on "did not crash".
- Make it deterministic: pin the time, seed the random number generator, isolate the file system, freeze the network.

A 30-second flaky loop is barely better than no loop. A 2-second deterministic loop is tight.

### Bugs that do not always happen

The goal is not a clean repro. The goal is a higher reproduction rate. Loop the trigger 100 times, run it in parallel, add stress, narrow the timing windows, inject sleeps. A bug that fails 50% of the time is debuggable. A bug that fails 1% of the time is not, so keep raising the rate.

### When you cannot build a loop

Stop and say so. List what you tried. Ask for one of these: access to the environment that reproduces it; a redacted captured artifact (a HAR file, a log dump, a crash report, a screen recording with timestamps); or permission to add temporary instrumentation in production. Do not go on to form hypotheses without a loop.

### Gate: a tight loop that goes red

Phase 1 is done when you can name **one command** (a script path, a test call, a curl) that you **already ran at least once** (show the call and its redacted output), and that is:

- [ ] **Red-capable**: it drives the real bug code path and asserts the person's exact symptom. It can go red on this bug and green once it is fixed. "Runs without errors" does not count.
- [ ] **Deterministic**: the same verdict every run. For a flaky bug, a pinned, high reproduction rate.
- [ ] **Fast**: seconds, not minutes.
- [ ] **Agent-runnable**: you can run it unattended. A person takes part only through `scripts/hitl-loop.template.sh`.

If you catch yourself reading code to build a theory before this command exists, stop. Jumping to a hypothesis is the exact failure this skill prevents. No red-capable command, no Phase 2.

## Phase 2: Reproduce and minimise

Run the loop. Watch it go red as the bug appears. Confirm:

- [ ] The loop shows the failure the person described, not a different failure nearby. The wrong bug gives the wrong fix.
- [ ] The failure reproduces across several runs, or, for a flaky bug, at a rate high enough to debug against.
- [ ] You captured the exact symptom (the error message, the wrong output, the slow timing), so later phases can show that the fix addresses it.

Then shrink the repro to the smallest scenario that still goes red. Cut inputs, callers, config, data and steps one at a time. Rerun the loop after each cut, and keep only what the failure needs. A minimal repro leaves fewer parts to suspect in Phase 3, and it becomes the clean regression test in Phase 5.

**Gate:** every remaining element is needed. Removing any one of them makes the loop go green. Do not go on until you have reproduced and minimised.

## Phase 3: Hypothesise

Write **3 to 5 ranked hypotheses** before you test any of them. One hypothesis anchors on the first plausible idea. Seed them with a trace of the affected subsystem and with `$ALEGRESTACK/skills/why/SKILL.md` for the regression history of the code.

Each hypothesis must be falsifiable. State the prediction it makes:

> If <X> is the cause, then <changing Y> makes the bug disappear, and <changing Z> makes it worse.

If you cannot state the prediction, the hypothesis is a hunch. Sharpen it or drop it.

Show the ranked list to the person before you test it. They often know something that reranks it at once ("we just changed #3"), or they already ruled one out. Do not block on it. If nobody answers, go on with your own ranking.

Then binary-search the cause. On each pass, take the split that cuts the most remaining problem space, get runtime evidence, and eliminate. When the program state is unclear, add instrumentation and read it as the code runs. Do not guess.

If two or more fixes that share one premise fail the same gate, stop and apply `$ALEGRESTACK/principles/attack-the-premise.md`. Write the premise down and test it before the next fix.

## Phase 4: Instrument

Each probe maps to one prediction from Phase 3. Change one variable at a time.

Use the tools in this order:

1. A debugger or a REPL, if the environment supports it. One breakpoint beats ten logs.
2. Targeted logs at the boundaries that tell the hypotheses apart.
3. Never "log everything and grep".

Tag every debug log with a unique prefix, such as `[DEBUG-a4f2]`. Cleanup then is one grep. Untagged logs survive. Tagged logs die.

**Performance regressions.** Logs are usually the wrong tool. Measure a baseline first (a timing harness, a profiler, a query plan), then bisect. Measure first, fix second. Follow `$ALEGRESTACK/skills/benchmark-checklist/SKILL.md` before you report any number.

**Gate:** the surviving mechanism is confirmed with runtime evidence before you plan the fix.

## Phase 5: Fix and regression test

Find the root cause with `$ALEGRESTACK/principles/fix-root-causes.md`. Ask whether the state that triggered the symptom is legitimate. If it is, handle it where the code broke. If it should never exist, a guard there hides the bug: find what produced the state. Fix the pattern everywhere it occurs, not only this instance.

Plan the fix. If it crosses a function boundary, run `$ALEGRESTACK/skills/architect/SKILL.md` first. Send the implementation to a subagent with a specific scope.

Write the regression test before the fix, but only at a **correct seam**. A correct seam is one where the test runs the real bug pattern as it happens at the call site. If the only seam is too shallow (a single-caller test when the bug needs several callers, a unit test that cannot replay the chain that triggered the bug), a test there gives false confidence. **If no correct seam exists, that is itself a finding.** Record it: the architecture prevents locking the bug down.

If a correct seam exists, follow `$ALEGRESTACK/skills/tdd/SKILL.md`:

1. Turn the minimised repro into a failing test at that seam.
2. Watch it fail for the intended reason. If you forced the red by changing code or a fixture, `diff` against a clean copy to prove the change landed before you trust it.
3. Apply the fix.
4. Watch the test pass.
5. Rerun the Phase 1 loop against the original, full scenario.

Verify on the same surface where the bug happened. The original repro must now pass. An inconclusive result, or a check on the wrong surface, is not a pass. Say so. Unit tests show the behavior of a branch, not the absence of the bug.

Stage the commits so that the failing test lands before the fix in the history (`$ALEGRESTACK/principles/sequence-verifiable-units.md`).

If finding the cause took a deep dig, propose the cheap, always-on signal (a log line, a metric, an assertion) that would have shown it at first look.

## Phase 6: Clean up

Do all of these before you call it done:

- [ ] The original repro no longer reproduces. Rerun the Phase 1 loop.
- [ ] The regression test passes, or the missing seam is recorded.
- [ ] All `[DEBUG-...]` instrumentation is gone. Grep the prefix and get no results.
- [ ] Throwaway prototypes and harnesses are deleted, or moved to a clearly marked debug location.
- [ ] The hypothesis that proved correct is stated in the commit or the PR body, so the next person learns from it.

Then open the PR with `$ALEGRESTACK/playbooks/opening-a-pr.md`.

**Reply:** what was broken, the root cause, the fix, and how you verified it. Paste the failing-then-passing repro output, redacted, word for word.

Adapted from Matt Pocock's skills (MIT): skills/engineering/diagnosing-bugs and docs/engineering/diagnosing-bugs.md, see LICENSES/pocock.txt; and from PStack (Lauren Tan, MIT): skills/poteto-mode/playbooks/bug-fix, see LICENSES/pstack.txt.
