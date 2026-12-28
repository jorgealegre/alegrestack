# PStack coverage

This table maps every upstream item the stack adopted to the stack file that now holds it and a literal phrase copied from that file. The pins are PStack at cursor/plugins `ab87fbc2134ca71833bfb23e44ac4cb398960053` (read 2026-12-06), Matt Pocock's skills at `a4351dd` (read 2026-12-28), Ponytail at `c018488` (read 2026-12-21), and Thermo-Nuclear at cursor/plugins `ab87fbc2134ca71833bfb23e44ac4cb398960053`. `python3 checks/workflow.py` fails when a cited file is missing or its phrase is absent. PStack has 86 items here: 78 adopted under PStack's own names, `no-prose` adopted inside `stack-health`, and seven left out because they are Cursor-only, a cloud fleet, or covered by `sharpen`.


## PStack: command skills

| Source | Item | Stack file | Phrase |
|---|---|---|---|
| PStack | `architect` | `skills/architect/SKILL.md` | "Try each interface at a real call site. Write the caller code" |
| PStack | `arena` | `skills/arena/SKILL.md` | "Write the rubric: 3 to 6 concrete, gradeable criteria for success on" |
| PStack | `automate-me` | left out: mines personal transcripts into a personal mode; the stack improves skills through next and reflect | - |
| PStack | `benchmark-checklist` | `skills/benchmark-checklist/SKILL.md` | "Write down the claim that you expect to make, in the words you would ship" |
| PStack | `blast-radius` | `skills/blast-radius/SKILL.md` | "Listing the callers is not the job. An agent can grep" |
| PStack | `bro` | `skills/bro/SKILL.md` | "Start again in everyday words. Do not only shorten the same explanation" |
| PStack | `correct` | `skills/correct/SKILL.md` | "Try the levels in this order. Use a lower level only when" |
| PStack | `create-formal-verification-skill` | `skills/create-formal-verification-skill/SKILL.md` | "Pick the tool that answers the question at the lowest cost" |
| PStack | `create-verification-skill` | `skills/create-verification-skill/SKILL.md` | "Interview the repository, not the user" |
| PStack | `figure-it-out` | `skills/figure-it-out/SKILL.md` | "Split the work into atomic units that can land independently. Put the riskiest unknown first" |
| PStack | `how` | `skills/how/SKILL.md` | "Spawn one subagent that explores and explains in one pass" |
| PStack | `in-your-own-words` | `skills/in-your-own-words/SKILL.md` | "Separate what the user said from what you inferred" |
| PStack | `interrogate` | `skills/interrogate/SKILL.md` | "A finding survives only when a run proves it" |
| PStack | `ketchup` | `skills/ketchup/SKILL.md` | "Keep what happened under 100 words, not counting pictures" |
| PStack | `ketchup-video` | left out: Cursor-only slide-video renderer; the stack's catch-up is the written ketchup reply | - |
| PStack | `maintain-formal-verification-skill` | `skills/maintain-formal-verification-skill/SKILL.md` | "Edit only the verification: models, harnesses, property files, and the verify skill itself" |
| PStack | `maintain-verification-skill` | `skills/maintain-verification-skill/SKILL.md` | "Start one read-only subagent for each feature file, all in one message" |
| PStack | `make-bot-ui` | left out: Cursor-only page that posts to a Cursor or Grok cloud webhook routine | - |
| PStack | `no-comments` | `skills/no-comments/SKILL.md` | "A business rule or a decision found in a comment moves to the tracker" |
| PStack | `poteto-help` | left out: Cursor-only help router for PStack setup; START.md and README route instead | - |
| PStack | `poteto-mode` | `START.md` | "Moments and the file each one needs" |
| PStack | `recall` | `skills/recall/SKILL.md` | "the default is the last 7 days), the topic if one is named" |
| PStack | `reflect` | `skills/reflect/SKILL.md` | "Mine this session for durable lessons, and route each one to an edit" |
| PStack | `setup-pstack` | left out: Cursor-only setup that writes the pstack-models rule file for Cursor; the stack pins models in `agents/` and `bin/alegrestack` links them | - |
| PStack | `sharpen` | `skills/sharpen/SKILL.md` | "Say what a top professional in this field would do here" |
| PStack | `show-me-your-work` | `skills/show-me-your-work/SKILL.md` | "A single TSV file, one row for each decision" |
| PStack | `statechart` | `skills/statechart/SKILL.md` | "Write each rule that the reader agrees to as an INVARIANT" |
| PStack | `no-prose` | `playbooks/stack-health.md` | "Prove the check fails on a real violation, then delete the prose it replaces" |
| PStack | `reframe` | left out: teaches the expert terms and rewrites the ask with them; `sharpen` already does this | - |
| PStack | `swarm` | `skills/swarm/SKILL.md` | "State the done predicate, and the artifact or report the swarm must return" |
| PStack | `tdd` | `skills/tdd/SKILL.md` | "Confirm that it fails for the intended reason. If it passes, or fails" |
| PStack | `teach` | `skills/teach/SKILL.md` | "Match the size to the question: run both for a subsystem" |
| PStack | `technical-writing` | `skills/technical-writing/SKILL.md` | "One document, one mode. Do not mix modes" |
| PStack | `typescript-best-practices` | `skills/typescript-best-practices/SKILL.md` | "is a runtime crash waiting to happen. Cast only after validation" |
| PStack | `unslop` | `skills/unslop/SKILL.md` | "No em dashes, no en dashes, and no hyphens used as dashes" |
| PStack | `why` | `skills/why/SKILL.md` | "Answer from the record, not from the code" |

## PStack: principles

| Source | Item | Stack file | Phrase |
|---|---|---|---|
| PStack | `attack-the-premise` | `principles/attack-the-premise.md` | "two or more fixes that share one premise have failed the same gate" |
| PStack | `boundary-discipline` | `principles/boundary-discipline.md` | "Validate, narrow types, and handle errors where data crosses a system boundary" |
| PStack | `build-the-lever` | `principles/build-the-lever.md` | "Do the first unit by hand, then build the tool and prove it" |
| PStack | `encode-lessons-in-structure` | `principles/encode-lessons-in-structure.md` | "Prefer a structural fix, then an executable check, then a short amendment" |
| PStack | `exhaust-the-design-space` | `principles/exhaust-the-design-space.md` | "Build 2-3 competing prototypes and compare them side by side before you commit" |
| PStack | `experience-first` | `principles/experience-first.md` | "When implementation convenience conflicts with user delight, choose delight" |
| PStack | `explain-the-number` | `principles/explain-the-number.md` | "Name the resource or code path that bounds the result" |
| PStack | `fix-root-causes` | `principles/fix-root-causes.md` | "Trace each symptom back to the first place the system went wrong" |
| PStack | `foundational-thinking` | `principles/foundational-thinking.md` | "Get the data shape right before you write logic, so the downstream code becomes obvious" |
| PStack | `guard-the-context-window` | `principles/guard-the-context-window.md` | "Limit files per phase, set turn budgets, account for mechanism costs" |
| PStack | `laziness-protocol` | `principles/laziness-protocol.md` | "Make the smallest change that solves the problem. Fewer lines beat" |
| PStack | `make-operations-idempotent` | `principles/make-operations-idempotent.md` | "Read the current state, compare it to the goal, and apply only the difference" |
| PStack | `migrate-callers-then-delete-legacy-apis` | `principles/migrate-callers-then-delete-legacy-apis.md` | "Migrate the callers and delete the old API in the same wave" |
| PStack | `minimize-reader-load` | `principles/minimize-reader-load.md` | "Collapse layers that only forward: wrappers with one caller, adapters with no second implementation" |
| PStack | `model-the-domain` | `principles/model-the-domain.md` | "Encode the domain in a data structure instead of scattering it across conditionals" |
| PStack | `never-block-on-the-human` | `principles/never-block-on-the-human.md` | "Proceed, then present. Do the work, show the result" |
| PStack | `outcome-oriented-execution` | `principles/outcome-oriented-execution.md` | "Converge on the target architecture. Do not preserve smooth intermediate states with throwaway compatibility code" |
| PStack | `prove-it-works` | `principles/prove-it-works.md` | "Verify every output against the real artifact, not a proxy, a self-report, or" |
| PStack | `redesign-from-first-principles` | `principles/redesign-from-first-principles.md` | "Do not bolt the change onto the existing design. Redesign as if" |
| PStack | `separate-before-serializing-shared-state` | `principles/separate-before-serializing-shared-state.md` | "Eliminate the sharing first. Serialize structurally only when one shared writer is a real invariant" |
| PStack | `sequence-verifiable-units` | `principles/sequence-verifiable-units.md` | "Check each unit before the next, and do not advance until" |
| PStack | `subtract-before-you-add` | `principles/subtract-before-you-add.md` | "Remove dead code, redundant validators, and stub references first, then build on the simpler base" |
| PStack | `test-behavior-not-implementation` | `principles/test-behavior-not-implementation.md` | "Judge each test against two imagined edits" |
| PStack | `type-system-discipline` | `principles/type-system-discipline.md` | "If two arguments share a primitive type but mean different things" |

## PStack: playbooks

| Source | Item | Stack file | Phrase |
|---|---|---|---|
| PStack | `authoring-a-skill` | `playbooks/authoring-a-skill.md` | "Identify the real decision or mistake the change addresses, and check it" |
| PStack | `autonomous-run` | `playbooks/autonomous-run.md` | "State the exit condition as a checkable predicate before the first iteration" |
| PStack | `autopilot-full` | left out: Cursor cloud fleet of owners with hourly audits; autopilot-stack is the local form | - |
| PStack | `autopilot-stack` | `playbooks/autopilot-stack.md` | "Spawn one owner (a subagent) per PR, in its own worktree" |
| PStack | `babysit` | `playbooks/babysit.md` | "Declare the mode in your first line, before any poll" |
| PStack | `bug-fix` | `playbooks/bug-fix.md` | "Every shipped line traces to runtime evidence" |
| PStack | `bugbot-triage` | `playbooks/bugbot-triage.md` | "Classify each Bugbot thread before acting" |
| PStack | `eval` | `playbooks/eval.md` | "Use none of these words in any directory, file, or prompt the candidate sees" |
| PStack | `feature` | `playbooks/feature.md` | "Disjoint files, services, or layers parallelize. Shared writes serialize" |
| PStack | `hillclimb` | `playbooks/hillclimb.md` | "Core discipline: one change, one measurement, keep or revert" |
| PStack | `investigation` | `playbooks/investigation.md` | "Investigation requests are read-only. They produce a cited explanation or a recommendation" |
| PStack | `multi-phase-plan` | `playbooks/multi-phase-plan.md` | "Settle open questions by prototype before you write" |
| PStack | `opening-a-pr` | `playbooks/opening-a-pr.md` | "Work from a git worktree off trunk, and keep unrelated work out of it" |
| PStack | `pause-safely` | `playbooks/pause-safely.md` | "Stop at a safe boundary. Finish the current atomic step or back out of it" |
| PStack | `perf-issue` | `playbooks/perf-issue.md` | "Do not claim a performance ceiling without running it first" |
| PStack | `prototype` | `playbooks/prototype.md` | "Scope the decision the prototype exists to make" |
| PStack | `refactoring` | `playbooks/refactoring.md` | "Pin the behavior contract first" |
| PStack | `runtime-forensics` | `playbooks/runtime-forensics.md` | "Capture the live signal on the matching surface" |
| PStack | `session-pickup` | `skills/ketchup/SKILL.md` | "Find the branch and worktree, the dirty files, what already landed" |
| PStack | `shipping` | `playbooks/shipping.md` | "Land only the contiguous verified run rooted at the bottom" |
| PStack | `trace-forensics` | `playbooks/trace-forensics.md` | "Dump the trace or heap snapshot into sqlite, one row per sample, frame, or node" |
| PStack | `visual-parity` | `playbooks/visual-parity.md` | "no harness modifications, no baseline tampering, no component restructuring to make a diff pass" |
| PStack | `worktree-cleanup` | `playbooks/worktree-cleanup.md` | "Treat the bucket as advice, not permission" |

## PStack: agent definitions and the worker brief

| Source | Item | Stack file | Phrase |
|---|---|---|---|
| PStack | `comment-sicko` | `skills/no-comments/comment-sicko.md` | "Edit nothing. Report a verdict for each comment" |
| PStack | `poteto-agent` | `agents/claude/alegre-worker.md` | "model: opus" |
| PStack | `worker` | `worker.md` | "Large outputs, logs and long files are read narrow: search first, then the lines needed" |

## Pocock, Ponytail and Thermo-Nuclear

| Source | Item | Stack file | Phrase |
|---|---|---|---|
| Pocock | `grilling` | `skills/grilling/SKILL.md` | "There is no limit on how many questions one message carries" |
| Pocock | `tdd` (mock drift) | `skills/tdd/SKILL.md` | "has a mock that returns or raises what the real dependency never would" |
| Pocock | `domain-modeling` (generic nouns) | `skills/architect/SKILL.md` | "is qualified by the concept that owns it" |
| Pocock | `diagnosing-bugs` | `skills/diagnosing-bugs/SKILL.md` | "(show the call and its redacted output), and that is" |
| Ponytail | `ponytail` | `skills/ponytail/SKILL.md` | "Think like a lazy senior developer. The best code is the code nobody wrote" |
| Ponytail | `ponytail-review` | `skills/ponytail/SKILL.md` | "the diff adds a new abstraction (a type, protocol, module, layer, wrapper or generic mechanism)" |
| Ponytail | `ponytail-debt` | `skills/ponytail/SKILL.md` | "List the deferred shortcuts that still live in comments" |
| Ponytail | `ponytail-audit` | `skills/ponytail/SKILL.md` | "When Jorge asks what can be deleted, or asks for a codebase audit" |
| Ponytail | `ponytail-task-to-pr` (rejected findings in the re-review brief) | `skills/alegre-review/references/triage.md` | "the reader raises one again only with a new concrete case" |
| Thermo-Nuclear | `thermo-nuclear-code-quality-review` | `skills/thermo-nuclear/SKILL.md` | "Working code is not the bar. The bar is code that feels inevitable in hindsight" |
Ponytail's `ponytail-gain` and `ponytail-help` and its subagent start hook are not adopted: the stack has no token-savings report, help screen or session hook, and `skills/ponytail/SKILL.md` runs the lens in a fresh agent instead. Only `ponytail-review`, `ponytail-audit` and `ponytail-debt` live on as modes inside that one skill. From `ponytail-task-to-pr` the stack takes only the list of rejected findings that each re-review brief carries; its wait for a go and its open PR are not adopted.
