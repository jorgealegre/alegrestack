---
name: swarm
description: Fan out N parallel workers, collect them, and return one report with a fixed PASS, ISSUES or BLOCKED contract; use for "swarm this", parallel coverage, races between approaches, test gauntlets and exploration.
disable-model-invocation: true
---

# Swarm

## Start

Before you launch anything, open the task list with one entry for each phase:

1. Frame
2. Fan out
3. Aggregate
4. Report

## Phase A: Frame

1. State the done predicate, and the artifact or report the swarm must return.
2. Choose the shape: partition the work into slices (for an investigation, one slice per unanswered question, each with its source scope and return format), race N workers on identical briefs, or mix both. For a race or a mixed shape, declare the selection rule before you start any worker: `first pass`, `rank all` or `best-of`.
3. Pick each worker's agent type for the job (`$ALEGRESTACK/START.md`, Subagents): `alegre-worker`, `alegre-reviewer`, `alegre-scout` or `alegre-verifier`. For a race between models, name each arm's model up front. An arm on a model from another vendor runs through `$ALEGRESTACK/skills/second-opinion/SKILL.md` where one is available.
4. Give each worker its own writable output when it writes: its own file, its own folder, or its own git worktree. When workers verify or measure commits, each brief names the exact commit hashes. A measurement brief also names the method: the sample count, what one sample is, and the order of the runs. The worker records both in its result.

## Phase B: Fan out

Start all N workers at once, in the background, with the session's agent-start tool. Give each worker that edits code its own worktree, through the tool where it offers one. Workers never commit, stash, reset, switch branches or push. Each brief starts with "Read `$ALEGRESTACK/worker.md`".

Every brief stands alone. It holds the goal, the scope, the exact slice or race arm, how to verify, and what to report. It names the bounded file set, the owner of each output, the base revision, the finish condition and the stop conditions. Cut a large trace or log to the relevant window before you hand it over. Duplicate a review only when a second independent opinion has a named purpose. When a new objective changes a worker's task, give it a fresh brief and base revision. Reports use `PASS`, `ISSUES` or `BLOCKED`, with evidence. A worker that can prove a defect reports `ISSUES` and lists every issue it can prove, not only the first one.

If a worker drops out, go on with N-1 and note it.

Keep the lead's context small in a wide fan-out. A worker that can write puts its full result in a file and reports at most 150 words. A reader that cannot write gets a word limit that fits what the lead must decide, and the lead saves a long report to a file at once. Past about ten workers, give merges and comparisons to a worker too, and read their conclusions. Workers that search the web share one search allowance: start web research in waves of three or four, not nine at once.

## Phase C: Aggregate

Read the final results. If a result does not record the commit hashes and the method that its brief names, drop it and start that worker again once. After a second miss, record a gap. **A gap is not a pass.** For coverage, every required slice needs a result. For a race, apply the selection rule you declared up front: first pass, rank all or best-of. Do not paste raw worker output.

Check the work, not only the summary. Spot-check the files, commits or artifacts that a `PASS` claims. You own every worker's result.

## Phase D: Report

Return one consolidated report in the chat:

- a result table (slice or arm, verdict, evidence);
- one line for each issue;
- the gaps and dropouts;
- the race rule, when you used one;
- any independent opinion that mattered and that you could not get.

The lead owns the final judgment.

Adapted from PStack (Lauren Tan, MIT): skills/swarm. See LICENSES/pstack.txt.
