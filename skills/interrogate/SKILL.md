---
name: interrogate
description: Send adversaries on several models to break a change or design, keeping only findings that a run proves; use for "interrogate", "adversarial review", "multi-model review", "challenge this", "stress test this code", "find blind spots", "tear this apart", or a review with a named risk or an expensive design.
disable-model-invocation: true
---

# Interrogate

Adversaries try to break a change or a design. A finding survives only when a run proves it. Report the findings. Do not apply fixes.

## Frame

1. Pin the scope. The scope is what the user names. Otherwise it is the branch diff from its merge base with the base branch, through the working tree, including uncommitted changes.
2. State the intent with the **in-your-own-words** skill (`$ALEGRESTACK/skills/in-your-own-words/SKILL.md`), from the user's message, the commits, the ticket and the PR description. When the intent is unclear, ask the user.

## Fan out

Use arena's runner and isolation steps (`$ALEGRESTACK/skills/arena/SKILL.md`, Phase A steps 3 and 4, and Phase B), with these changes:

1. **Pick the adversaries.** The default is three adversaries: two `alegre-worker`s at different efforts, and a model from the other vendor in its own worktree (`$ALEGRESTACK/skills/second-opinion/SKILL.md`, runner mode). If the other vendor is down, a third `alegre-worker` takes its seat, and the report says so.
2. **Isolate each adversary.** Give each one its own git worktree at the scope's head: start it with the host's worktree isolation (`isolation: "worktree"` on Claude's `Agent` or T3's `delegate_task`), which also lets it start before the challenge is recorded. Copy the scope's uncommitted changes into each worktree.
3. **Spawn them all in one message, in the background.**
4. **Give each adversary the scope, the intent, the project's ledger of misses (wherever the project's `ALEGRESTACK.md` names it) and this brief,** in place of arena's task and rationale:

> Read `$ALEGRESTACK/worker.md` before anything else. Break this change. Prove each finding with a run against the real code, such as a failing test, a repro script, or command output that shows the wrong behavior. For a design or plan, run a prototype or probe the current tree. Keep repros in your own worktree. Report each finding with a title, the exact command, the output it printed, and the output the intent requires. Leave out anything you did not run. That covers style, naming, structure, and risks that need a future change to matter. No findings is a valid result.

Where a blind read matters, give the adversaries the change and the relevant contracts before any of the author's rationale.

## Verify

Verify each finding by rerunning its command yourself, in the adversary's worktree (arena Phase F). Keep a finding when the output shows the failure and the failure breaks the intent. Drop the rest. Merge findings that share a root cause.

Skip arena Phases C, D and E. Adversaries find different failures, so the verdict keeps every verified finding, not one adversary's list.

Remove the adversaries' worktrees after you copy their repro scripts into the report or the evidence location.

## Output

- **Intent:** the restatement.
- **Findings:** for each verified finding, the command, its output, how it breaks the intent, and the adversaries that found it. Say "no verified findings" when none survive.
- **Dropped:** for each adversary, the count of dropped findings and why.

Adapted from PStack (Lauren Tan, MIT): skills/interrogate. See LICENSES/pstack.txt.
