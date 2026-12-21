---
name: arena
description: Run N parallel candidates at the same task, pick a base by a hidden rubric, and graft the strongest parts of the losers into it; use for "arena this", "throw it in the arena", or when one attempt at a non-trivial artifact would lock in the wrong shape.
disable-model-invocation: true
---

# Arena

Before you launch anything, open a task list with one entry per phase: Frame, Fan out, Cross-judge, Pick, Graft, Verify.

## Phase A: Frame

Every candidate gets the same prompt, so the prompt is the contract.

1. State the artifact that each candidate produces.
2. Write the rubric: 3 to 6 concrete, gradeable criteria for success on *this* task. The rubric is the picker's tool in Phase D. Do not show it to the candidates. Candidates see only the task.
3. Pick the runners. The default is three runners:
   - an `alegre-worker`,
   - a second `alegre-worker` at a different effort,
   - a model from the other vendor, writing only inside its own worktree (`$ALEGRESTACK/skills/second-opinion/SKILL.md`, runner mode).

   If a runner is not available, drop that seat, keep at least two runners, and say so. Spawn more runners when you want several design directions. Repeat one model when the work is limited by generation, not by judgment. Start each runner that is not a race seat as an agent type per the Subagents section of `$ALEGRESTACK/START.md`.
4. Give each candidate its own output location: a git worktree where possible (the host's `isolation: "worktree"`, which a project's stage gate lets start before the build), otherwise `<scratchpad>/arena-<slug>/candidate-<n>/` (`$ALEGRESTACK/principles/separate-before-serializing-shared-state.md`).

## Phase B: Fan out

Spawn all N subagents in one message, in the background. Give each one:

- "Read `$ALEGRESTACK/worker.md` before anything else."
- the task,
- the path to the shared grounding (files, not pasted context),
- its own output path,
- the instruction to produce the artifact and a short rationale that names the alternatives it considered and what it rejected.

If a candidate produces no output, continue with N-1 and note the dropout.

## Phase C: Cross-judge

After all Phase B candidates finish, spawn one read-only judge. The judge must come from a different vendor than the session's model: consult mode in `$ALEGRESTACK/skills/second-opinion/SKILL.md`. If no other vendor is available, use a fresh subagent and say that the vendor check did not run. If you do not know the session's model, say that the vendor check did not run.

While you read in Phase D, the judge scores each candidate, by path label, on each rubric criterion, and recommends a base.

## Phase D: Pick a base

Read every candidate end to end before you pick. Score each candidate against the rubric criterion by criterion, not on overall feel. Compare your scores with the judge's when Phase C ran one. Agreement on the base confirms the pick. Disagreement means that one of you is biased or the rubric was ambiguous. Read both rationales before you decide.

Pick the base that a future maintainer can extend most easily without breaking invariants. When two candidates feel tied, prefer the cleaner boundary or the smaller API (`$ALEGRESTACK/principles/laziness-protocol.md`).

## Phase E: Graft

Walk each losing candidate once more for what is worth porting into the base. This is usually one or two things per candidate, not most of it. Fold each graft in by hand, so that the result stays coherent under one mental model (`$ALEGRESTACK/principles/redesign-from-first-principles.md`). Do not paste mechanically.

If the candidates converge on one shape, that is strong agreement. Note it and ship the consensus shape. No graft is needed. If the candidates diverge wildly, Phase A was under-specified. Reframe and run again. Do not average the divergence.

## Phase F: Verify

Verify the synthesized artifact like any other output (`$ALEGRESTACK/principles/prove-it-works.md`, and `$ALEGRESTACK/skills/alegre-verify/SKILL.md` for a product change). If verification finds a problem that the arena missed, one of two things happened:

- Phase A was wrong. Reframe and run again.
- A candidate caught the problem and you missed the graft. Go back to Phase E.

Do not paper over it.

## Outputs

One synthesized artifact, with a short synthesis note beside it. The note names:

- the base and why,
- the judge's verdict, or that Phase C skipped the judge or the vendor check,
- each graft with its source candidate,
- what you rejected and why,
- any convergence or dropouts,
- the verification result.

Clean up the candidate worktrees after the note is written. Keep the note and the evidence.

Adapted from PStack (Lauren Tan, MIT): skills/arena. See LICENSES/pstack.txt.
