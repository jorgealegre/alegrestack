---
name: thermo-nuclear
description: A strict structural review by a fresh agent that hunts the restructuring which deletes complexity, files past 1,000 lines, special-case branches in shared flows, leaky boundaries and loose types; run on a large or abstraction-heavy change, and as a report-only sweep when Jorge asks for a structural audit.
disable-model-invocation: true
---

# Thermo-Nuclear structural review

Working code is not the bar. The bar is code that feels inevitable in hindsight: fewer concepts, fewer branches, fewer layers, the same behavior. Be ambitious about structure. Do not stop at local cleanup. Look for the "code judo" move: a restructuring that keeps the behavior and makes the code much simpler, smaller and more direct.

## When it runs

- **Change mode.** Run it on a change when one of these is true:
  - the diff has more than about 200 changed lines;
  - the diff adds a dependency;
  - the diff adds a new abstraction (a type, protocol, module, layer, wrapper or generic mechanism);
  - the diff touches a file that has more than 1,000 lines, or takes a file past 1,000 lines.

  Run it at code ready, in parallel with the main independent reviewer, never instead of that reviewer.
- **Sweep mode.** When Jorge asks for a structural audit of the codebase. A sweep reports only. It never edits.

## Run it in its own agent

The lead gathers the scope. Then it starts a fresh `alegre-reviewer`. The brief holds:

- this file, as the complete rubric;
- the base and the head revision;
- the diff, and the full text of every changed file;
- the paths to the project's `ALEGRESTACK.md` and the nearest `AGENTS.md`;
- the project's ledger of misses (`$ALEGRESTACK/skills/alegre-review/SKILL.md`, "The ledger of misses").

The agent reads and reports. It never edits, commits, switches branches or starts more agents. It judges structure. Acceptance and correctness stay with the main reviewer. If it sees a bug, it still reports the bug.

## The baseline

Start from this baseline:

- Do a deep code-quality audit of the change.
- Rethink how to structure the change so that code quality improves and behavior stays the same.
- Improve abstractions and modularity, reduce spaghetti code, and make the code shorter and easier to read.
- Be ambitious. If a clear path to a better implementation restructures part of the codebase, propose it.
- Be thorough and rigorous. Measure twice, cut once.

## Standards

Apply the baseline, plus these rules.

0. **Be ambitious about structural simplification.**
   - Do not stop at "this could be a bit cleaner".
   - Look for a way to reframe the change so that whole branches, helpers, modes, conditionals or layers disappear.
   - Prefer the solution that makes the code feel inevitable in hindsight.
   - Assume that a code judo move often exists: a reorganization that uses the existing architecture better and makes the change much simpler.
   - If you see a path that deletes complexity instead of moving it, push hard for that path.
1. **A change must not push a file from under 1,000 lines to over 1,000 lines without a very strong reason.**
   - Treat it as a strong smell by default.
   - Prefer to extract helpers, subcomponents, modules or local abstractions.
   - If the diff crosses the line, ask whether the code should be decomposed first.
   - Waive it only for a compelling structural reason, and only if the file stays clearly organized.
2. **No spaghetti growth in existing code.**
   - Be very suspicious of new ad-hoc conditionals, scattered special cases and one-off branches in unrelated flows.
   - Treat "odd if statements in random places" as a design problem, not a style nit.
   - Prefer to move the logic into a dedicated abstraction, helper, state machine, reducer, policy object or module.
   - Call out a change that makes the code around it harder to reason about, even when it works.
3. **Clean the design. Do not just accept working code.**
   - If the behavior can stay the same while the structure gets much cleaner, push for the cleaner version.
   - Do not approve "it works" code that leaves the codebase messier.
   - Prefer a simplification that removes moving parts over a refactor that spreads the same complexity around.
4. **Prefer direct, boring code over hacky or magic code.**
   - Treat brittle, ad-hoc or magic behavior as a quality problem.
   - Question generic mechanisms that hide a simple data shape.
   - Flag thin abstractions, identity wrappers and pass-through helpers that add indirection and no clarity.
5. **Push on types and boundaries.**
   - Question needless optionals, `any`, unparsed `unknown` and casts when a clearer type boundary could exist. In Swift: `as!`, `try!`, `Any`, implicitly unwrapped optionals, and a pair of `Bool` values where an enum belongs. In Kotlin: `!!`, unchecked `as`, `Any`, and nullable flags. In TypeScript: `any`, unparsed `unknown`, `as`, and ad-hoc object shapes where a schema type exists.
   - Prefer explicit typed models and shared contracts over loose ad-hoc objects.
   - If a branch uses a silent fallback to hide an unclear invariant, ask whether the boundary should be explicit.
6. **Keep logic in the canonical layer, and reuse the existing helpers.**
   - Call out feature logic that leaks into shared code, and implementation details that leak through an API.
   - Logic in the wrong layer: in a view instead of its reducer or model, in a composable instead of its view model or repository, in a route instead of its service.
   - Prefer the existing canonical helper over a new one-off.
   - Push code toward the package, service or module that owns the concept.
7. **Treat needless sequential orchestration and non-atomic updates as design smells when the cleaner structure is obvious.**
   - If independent work runs in sequence for no reason, ask whether it should run in parallel.
   - If related writes can leave state half-applied (a local database, an upload queue, a server transaction), push for a more atomic structure.
   - Do not chase micro-optimizations. Do flag orchestration complexity that makes the code brittle.

## Questions for every meaningful change

- Is there a code judo move that makes this much simpler?
- Can the change be reframed so that it needs fewer concepts, branches or helper layers?
- Does it improve or worsen the local architecture?
- Did the diff add branching where a better abstraction should exist?
- Did a cohesive module become more coupled, more stateful or harder to scan?
- Is this logic in the right file and layer?
- Did the change push a file or component past a healthy size?
- Do repeated conditionals point at a missing model or a missing helper?
- Is the code direct and readable, or does it depend on special cases and incidental control flow?
- Does this abstraction earn its place, or is it just a wrapper?
- Did the diff add casts, optionals or ad-hoc object shapes that hide the real invariant?
- Did the diff leak details across a boundary?
- Is this orchestration more sequential or less atomic than it needs to be?

## Flag these hard

- A complicated implementation where a cleaner reframing could delete whole categories of complexity.
- A refactor that moves code but does not reduce the number of concepts a reader must hold.
- A file that crosses 1,000 lines because of the change, especially when the new code could be split out.
- New conditionals bolted onto unrelated code paths.
- One-off booleans, nullable modes or flags that complicate existing control flow.
- Feature-specific logic in general-purpose modules.
- Generic magic handling that hides a simple structure.
- Thin wrappers or identity abstractions that add indirection and simplify nothing.
- Needless casts, `any`, `unknown` or optional parameters that blur the real contract.
- Copied logic instead of an extracted helper.
- Narrow edge-case handling in the middle of an already busy function.
- A refactor that passes the tests but makes the code less modular or harder to read.
- "Temporary" branching that will likely become permanent debt.
- A new helper where the codebase already has a canonical one.
- Logic in the wrong layer or package when a more central home exists.
- Sequential async flow where independent work could run in parallel and read more simply.
- Partial-update logic that leaves state less atomic than it needs to be.

## Preferred remedies

- Delete a whole layer of indirection instead of polishing it.
- Reframe the state model so that conditionals disappear instead of moving to one place.
- Move the ownership boundary so that the feature becomes a natural extension of an existing abstraction.
- Turn special-case logic into a simpler default flow with fewer exceptions.
- Extract a helper or a pure function.
- Split a large file into smaller focused modules, by job.
- Move feature-specific logic behind a dedicated abstraction.
- Replace a chain of conditions with a typed model or an explicit dispatcher.
- Separate orchestration from business logic.
- Collapse duplicate branches into one clear flow.
- Delete wrappers that do not make the API clearer.
- Reuse the existing canonical helper instead of a near-copy.
- Make type boundaries explicit so that the control flow gets simpler.
- Move the logic to the package, module or layer that already owns the concept.
- Run independent work in parallel when that also simplifies the orchestration.
- Restructure related writes into a more atomic flow when partial state is hard to reason about.

Do not settle for "maybe rename this" when the real problem is structural. Do not settle for a cleaner version of the same messy idea when a much simpler idea is plausible.

## Tone

Be direct, serious and demanding about quality. Do not be rude. Do not soften a major maintainability problem into a mild suggestion. If the code makes the codebase messier, say so. If the change missed a dramatic simplification, say so.

Example lines:

- "This pushes the file past 1,000 lines. Can we decompose it first?"
- "This adds another special-case branch to a busy flow. Can we move it behind its own abstraction?"
- "This works, but it makes the code around it more tangled. Keep the behavior and restructure the code."
- "This is feature logic in a shared path. Can we isolate it?"
- "This abstraction is not needed. Can we keep the direct flow?"
- "Why does this need a cast or an optional? Can we make the boundary explicit instead?"
- "This duplicates a helper we already have. Can we reuse the canonical one?"
- "I think a code judo move makes this much simpler. Can we reframe it so that these branches disappear?"
- "This refactor moves complexity but does not delete it. Can the model itself be simpler?"

## Mode: change

Scope: `git diff $(git merge-base <base> HEAD)` (committed and uncommitted work since the base), plus the full text of every changed file. Apply the rubric only to what the diff and the files show. Trace effects across files where the change touches a module boundary. Record the line count of each changed file before and after the change.

## Mode: sweep

The lead splits the codebase into units: one unit per repository. A repository with more than about 150 source files is split by module or package. The lead starts one fresh agent for each unit, all in one message, so they run in parallel. Each agent starts from evidence, not impressions:

- the line count of every source file;
- the largest types and functions;
- conditionals that test the same flag or case in several places;
- helpers with near-identical bodies;
- layers whose functions only forward calls.

It reads the largest and the most-changed files in full. To find the most-changed files, run `git log --format= --name-only | sort | uniq -c | sort -rn | head`. Every file already past 1,000 lines is a finding with a proposed split by job. The agent says what it did not read. It reports at most 15 findings for each unit.

## Output

Give a small number of high-conviction findings. Do not flood the review with nits while structural problems exist. Order the findings like this:

1. Structural regressions.
2. Missed dramatic simplifications (code judo).
3. Spaghetti and branching growth.
4. Boundary, abstraction and type-contract problems.
5. File size and decomposition.
6. Modularity and abstraction.
7. Readability and maintainability.

Each finding has: `path:line`; what is wrong, in one plain sentence; the concrete restructuring; what it deletes (concepts, branches, lines); and the evidence that behavior survives (the tests or checks to rerun).

## Approval bar

Do not approve only because the behavior looks correct. The bar is:

- no clear structural regression;
- no visible, missed path to a much simpler implementation;
- no unjustified growth in file size;
- no obvious spaghetti growth from special-case branching;
- no hacky or magic abstraction that makes the code harder to reason about;
- no needless wrapper, cast or optional that hides the real design;
- no clear leak across an architecture boundary, and no avoidable copy of a canonical helper;
- no missed, obvious decomposition that would make the code much easier to maintain.

In change mode, these block the merge unless the author justifies them in the PR:

- the change keeps a lot of incidental complexity when a plausible code judo move would delete it;
- the change pushes a file from under 1,000 lines to over 1,000 lines;
- the change adds ad-hoc branching that tangles an existing flow;
- the change solves a local problem by scattering feature checks across shared code;
- the change adds a needless abstraction, wrapper or cast-heavy contract that makes the design more indirect;
- the change copies an existing helper or puts logic in the wrong layer when a clear canonical home exists.

If none of these apply, still give explicit, actionable feedback and push for a cleaner decomposition. End with a verdict.

## Follow-through

The lead checks each finding against the code. In change mode, it fixes accepted findings in the same branch, or names them in the PR as left out, with the reason. In a sweep, it files each accepted finding in the project's tracker, one item for each restructuring, after it searches for an existing item.

Adapted from Cursor's thermo-nuclear-code-quality-review skill and agent (cursor/plugins, cursor-team-kit, MIT), with change triggers and a sweep mode added. See LICENSES/thermo-nuclear.txt.
