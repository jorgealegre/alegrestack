---
name: create-formal-verification-skill
description: Generate a project-local skill that formally verifies the code where a bug costs the most and tests reach the least, in any language, with whichever verification tool fits; use for "model-check this race", "prove this invariant", or when concurrency, retries, sync, state machines, parsers or unsafe code need more than tests.
disable-model-invocation: true
---

# Create a formal verification skill

A test checks the cases that someone thought to write. Formal verification checks every case in a stated scope: every order of steps in a model, every input up to a bound, or every input. This skill finds the part of the repository where that matters most, verifies one property of it, and leaves a project-local skill that lets the next agent check a change against that property.

Write that skill for an agent that reads it cold, in the middle of a change, and has never seen your work. The user must be able to trust the result and act on it without learning the verification language.

## Choose the target from the code

Answer from the codebase. Ask the user only what you cannot observe. If the user named an area or a bug, start there.

A good target is a promise that the code makes, where a break harms users and tests rarely reach the case that breaks it. Examples: one accepted payment settles an invoice only once; a retried sync upload never writes a row twice. State the property in the product's terms. Choose the strongest such target in the repository, not the one that is easiest to verify.

## Let the question choose the tool

Pick the tool that answers the question at the lowest cost: a model checker, a proof assistant, an SMT-backed verifier, an existing property-test harness, or another tool.

- Whether events can happen in a bad order (interleaving, retries, concurrent writers) usually suits a model checker over a small model of the design. TLA+ is the default for that in any language. Enumerate a bounded set of states and operations, including retries.
- Whether the code itself behaves for every input (memory safety, overflow, a data-structure invariant) usually suits a verifier that runs on the code.
- If no verifier runs on this language, say so. Test the real code with generated inputs, not a hand model of the function.
- A property that must hold at every size, where a bound is not enough, can need a proof.

Prefer a tool that the repository's developers can install and run. Pin its version. Tell the user why you chose it.

## What makes it good

- **True to the code.** Every part of the model or proof points to code that a reviewer can open. Each model transition maps to a real entry point. What the verification treats as one indivisible step is one indivisible step in the code. Names come from this repository.
- **Able to fail.** A check that you have never seen fail proves nothing. Show each property failing on a broken variant of the code that it guards, such as a removed check or a reordered step.
- **Findings stay findings.** When the current code breaks the property, report it with the counterexample in the code's terms. Replay the failing sequence through the real code before you call it a product bug. Do not weaken the property or the model until it passes. Do not change product code unless the user asks.
- **Honest about scope.** Say what is verified, under which bounds and assumptions, and what is left out. A pass covers the model or the bound, not the whole system.
- **Readable without the tool.** State the property and the harm in one plain sentence each. Tell a counterexample as a short sequence of steps in the code's words.
- **Cheap to rerun.** One command, a reproducible tool version, and a run short enough that the next agent will use it on every relevant change.
- **Kept in step with the code.** Record which files and functions each check covers, and the commit at which you last confirmed that the verification describes them. When the covered code changes after that commit, the next agent can see that the verification needs another look.

## Generate the verify skill

Write a project-local skill in the project's own skills folder (the one where its other local skills live), and list it in the project's `ALEGRESTACK.md` under "Run and verify" with one line on what only it holds. Give it frontmatter that names the area and says when to use it. Without frontmatter, the skill never registers.

From the skill alone, the next agent must be able to:

- tell whether a change touches the verified code,
- run the check,
- tell a real bug from a modeling error,
- update the verification when a change is intended.

Put the coverage record and the sync commit in the skill. Tell the next agent to move the sync commit forward only after it confirms that the verification describes the code at the new commit. Use this repository's real commands, paths and nouns. Leave no placeholders.

If the check is a TLA+ model, tell the next agent to read every result with the **statechart** skill (`$ALEGRESTACK/skills/statechart/SKILL.md`). It shows each invariant violation that the checker finds as its shortest path in plain words. When the check passes, statechart draws a chart of how the system moves between states. Refer to statechart by name only. Its commands, options and file paths change between releases and machines, so copy none of them into the generated skill or its scripts.

## Prove it before you hand off

1. Follow the generated skill once, as the next agent would, on a scratch change that breaks the property in the real code. The skill must catch the break.
2. Drop the scratch change. Confirm that the check is back where it started: passing, or failing only on the findings that you will report.
3. If the skill misses the break or a step does not run, fix the skill or the verification, not the scratch change.

A verify skill that was never run is a draft.

## Hand off

Tell the user:

- what you verified,
- which tool you used and why,
- the bounds,
- what the check found, in plain words,
- how to run it,
- what it does not cover.

Suggest a second target only if you found a close one. Point the user at `maintain-formal-verification-skill` (`$ALEGRESTACK/skills/maintain-formal-verification-skill/SKILL.md`) for bringing the verification back in line after changes that did not recheck it.

Adapted from PStack (Lauren Tan, MIT): skills/create-formal-verification-skill. See LICENSES/pstack.txt.
