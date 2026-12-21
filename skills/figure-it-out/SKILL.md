---
name: figure-it-out
description: Design an auditable playbook when no narrower one fits (a large migration, an ambitious multi-part change, or work that a human reviews after stepping away), scaling rigor to the task, running a hypothesis loop and logging decisions; use for "figure it out" or when no playbook in playbooks/README.md matches the task.
disable-model-invocation: true
---

# Figure it out

When the task matches no playbook in `$ALEGRESTACK/playbooks/`, design one. The deliverable before any code is the workflow itself: a sequence of phases that scales rigor to the task, runs the scientific method, and leaves a decision trail that a human can audit after stepping away.

## Start

Open a task list. Its first item is: read the Principles index in `$ALEGRESTACK/START.md`. Then add the phases below as tasks.

## Phase A: Frame

Ground first, then commit. Do not start the run until you can state:

- **The definition of done**, as a falsifiable predicate: a check that can come out false (`$ALEGRESTACK/principles/prove-it-works.md`).
- **The scope, quantified:** rough units and effort, plus the blockers that grounding found.
- **The rigor level, biased high.** One-way doors and a high blast radius get more rigor. Reversible, low-stakes steps get less. Rigor means gates and artifacts, not "try harder".

Present the framing and the tradeoffs before you commit to a long run. Present it as a plain summary, at most ten short lines: what the work is about, what will exist afterwards, how, and what it leaves out. Reversible work proceeds without waiting (`$ALEGRESTACK/principles/never-block-on-the-human.md`). A run of several hours earns one checkpoint.

## Phase B: Design the workflow

Split the work into atomic units that can land independently. Put the riskiest unknown first. Scaffold and verification come before features (`$ALEGRESTACK/principles/foundational-thinking.md`).

- Build the verification harness before the work. Capture the baseline from the state before the change, so that each check reads as "old value versus new value".
- For a one-way-door design decision, run the **architect** skill (`$ALEGRESTACK/skills/architect/SKILL.md`), which runs **arena** for a large or contested design. Skip it for mechanical work whose shape is already concrete. A second arena over a settled design is over-engineering (`$ALEGRESTACK/principles/laziness-protocol.md`).
- Decide what fans out. Parallelize only across seams. Give each worker its own worktree or branch (`$ALEGRESTACK/principles/separate-before-serializing-shared-state.md`). Do not over-fan. Choose each subagent's agent type per the Subagents section of `$ALEGRESTACK/START.md`.
- Write the designed phase list down, on the ticket in the project's tracker (its `ALEGRESTACK.md`). That list is what the human reviews.

Then execute the design. Add its steps to the task list as concrete items between the Phase C and Phase D entries. Run each step under the Phase C loop. Write the Phase D log as you go, one row as each step lands. Do not save the whole trail for the end.

## Phase C: Run the loop

Each unit is an experiment.

1. State the hypothesis.
2. Make the smallest change.
3. Measure against the predicate, on the real artifact.
4. Keep the change if it advanced. Revert it if it did not.

Verify each unit before you start the next one. Do not batch the checks at the end (`$ALEGRESTACK/principles/sequence-verifiable-units.md`).

- Verify by inspecting the artifact, never by a self-report. When something passes too easily, suspect the observation method before the system.
- Pair delegated work with a judge. If a worker games the gate, reset and harden the contract. If the gate itself is wrong, fix the gate in its own change. Do not route around it.
- A verdict is VERIFIED, NOT VERIFIED or INCONCLUSIVE. Inconclusive is not a pass. Do not hide a negative.
- If two or more fixes that share one premise fail the same gate, stop. Write the premise down and test it directly before the next fix (`$ALEGRESTACK/principles/attack-the-premise.md`).

## Phase D: Keep the audit trail

Log the run with the **show-me-your-work** skill (`$ALEGRESTACK/skills/show-me-your-work/SKILL.md`). Work that needs this skill is usually ambitious enough to commit the trail, so that the reviewer can read it in the PR. Link the trail from the ticket. The trail plus the diff is what lets the human come back and trust the work.

## Phase E: Verify and hand back

Check the whole against the Phase A predicate on the real product, not only the harness (`$ALEGRESTACK/skills/alegre-verify/SKILL.md`). Turn any correction that recurred into a gate, a lint rule, a check or a script (`$ALEGRESTACK/principles/encode-lessons-in-structure.md`, and the **correct** skill).

**Reply:** the playbook you designed, the rigor level and why, the path of the decision trail, what is verified against the predicate, and what is still open.

Adapted from PStack (Lauren Tan, MIT): skills/figure-it-out. See LICENSES/pstack.txt.
