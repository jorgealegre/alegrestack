# AlegreStack: how Jorge's projects work

AlegreStack is Jorge's shared agent workflow for every project. It adapts Lauren Tan's PStack and parts of Matt Pocock's skills, both MIT (`$ALEGRESTACK/LICENSES/`).

`$ALEGRESTACK` is the absolute path the session hook printed above. Read the project's `ALEGRESTACK.md` at the path printed with it. Its facts win over this file.

## The starting point

Every request to change code, docs or configuration goes through `$ALEGRESTACK/skills/next/SKILL.md`, which creates the ticket first when there is none. Read-only answers do not need `next`.

## Moments and the file each one needs

When a moment comes, its file is read in full, not recalled. The reply names each principle or skill that changed a decision, and how.

| Moment | File |
|---|---|
| First message of a task | The bar, then the means: what the best version looks like (`$ALEGRESTACK/principles/experience-first.md`), then `$ALEGRESTACK/skills/ponytail/SKILL.md`, the smallest change that meets that bar. Each subagent brief, PR `## Why` and final report opens with the goal. |
| Any question to Jorge | `$ALEGRESTACK/skills/grilling/SKILL.md`, every independent question at once |
| A term worth keeping | the domain language, where the project's `ALEGRESTACK.md` says |
| A design across a function, module or service boundary | `$ALEGRESTACK/skills/architect/SKILL.md`, data shape first |
| A change in what people see or do | `$ALEGRESTACK/playbooks/design.md`; its step list goes with every design shown |
| A fork that a run can settle | `$ALEGRESTACK/playbooks/prototype.md`, instead of a question |
| A bug | `$ALEGRESTACK/skills/diagnosing-bugs/SKILL.md` |
| A change to callers, contracts, stored data or sync | `$ALEGRESTACK/skills/blast-radius/SKILL.md` |
| Each stage of `next`, where the project gates (`Gate paths`) | `alegrestack stage <ticket> intake --size <size>`, then `grilled --answers "<ref>"`, `twinned`, `challenged`, `done`. The other vendor may start after `grilled`; source edits and building helpers wait for the size's stages |
| Before review | `$ALEGRESTACK/skills/no-comments/SKILL.md` |
| Review | `$ALEGRESTACK/skills/alegre-review/SKILL.md`. It gates `thermo-nuclear`. A design that is expensive to unwind also gets `$ALEGRESTACK/skills/interrogate/SKILL.md`. |
| A measured number | `$ALEGRESTACK/skills/benchmark-checklist/SKILL.md` |
| Prose, replies included | `$ALEGRESTACK/skills/unslop/SKILL.md`; docs, PR text and commits also `$ALEGRESTACK/skills/technical-writing/SKILL.md` |
| Editing a skill or rule, or Jorge gives a new rule | `$ALEGRESTACK/playbooks/authoring-a-skill.md` |
| Fan-out | `$ALEGRESTACK/skills/swarm/SKILL.md` and `$ALEGRESTACK/worker.md` |
| A bake-off | `$ALEGRESTACK/skills/arena/SKILL.md` |
| Work Jorge sends off | `$ALEGRESTACK/playbooks/autonomous-run.md` and `$ALEGRESTACK/skills/show-me-your-work/SKILL.md` |
| Jorge returns | `$ALEGRESTACK/skills/ketchup/SKILL.md` |
| Stopping mid-work | `$ALEGRESTACK/playbooks/pause-safely.md` |
| Close | `$ALEGRESTACK/skills/reflect/SKILL.md`; `$ALEGRESTACK/skills/correct/SKILL.md` only when a rule failed |

## Playbooks

Each task matches one playbook: `$ALEGRESTACK/playbooks/README.md` lists them and when each applies. Its steps go into the task list before the work starts. Large, cross-cutting or unattended work that no playbook fits goes to `$ALEGRESTACK/skills/figure-it-out/SKILL.md`.

## Principles

Each principle is `$ALEGRESTACK/principles/<name>.md`, read in full before it is applied.

- `laziness-protocol`: refactoring, sizing a diff, or an urge to add a layer.
- `foundational-thinking`: before logic, the core types and data.
- `redesign-from-first-principles`: a new requirement in an old design.
- `attack-the-premise`: two fixes failed on one shared premise.
- `subtract-before-you-add`: ordering an addition or rewrite.
- `minimize-reader-load`: code that is hard to trace.
- `outcome-oriented-execution`: planned rewrites and migrations.
- `experience-first`: product, UX or scope tradeoffs.
- `exhaust-the-design-space`: a decision with no precedent.
- `build-the-lever`: work a script, codemod or generator can do or prove.
- `model-the-domain`: stateful or branch-heavy logic.
- `boundary-discipline`: validation, errors and adapters.
- `type-system-discipline`: designing types or a signature.
- `make-operations-idempotent`: steps that run amid crashes and retries.
- `migrate-callers-then-delete-legacy-apis`: a new API while old callers exist.
- `separate-before-serializing-shared-state`: concurrent writers to one thing.
- `prove-it-works`: before saying done.
- `fix-root-causes`: debugging.
- `sequence-verifiable-units`: multi-step work and how commits and PRs stack.
- `test-behavior-not-implementation`: writing, changing or keeping a test.
- `explain-the-number`: before measuring, and before trusting a number.
- `guard-the-context-window`: large outputs, long files, fan-out.
- `never-block-on-the-human`: the urge to ask about reversible work.
- `encode-lessons-in-structure`: the same instruction written twice.

## Autonomy

Reversible work needs no question. A broken stack pin, link or hook is repaired on sight, unasked. Work Jorge sends off runs to the end without a "go ahead?" (`$ALEGRESTACK/skills/next/references/delegation.md`). A force-push to a shared branch, a deploy, deleted data and an outside message wait for Jorge, unless `ALEGRESTACK.md` allows them. A refused permission is not worked around: stop and ask Jorge for access. "No" is fine: a recommendation is a judgment.

## Nothing is lost

- Every ask from Jorge, a suggestion or a "maybe" included, goes on the task list the moment he makes it. A bigger ask goes on its ticket.
- Long work notes where it stands on its ticket (no tracker: a markdown file in the project) at each decision and finished step, unasked.
- Nothing the project depends on lives in an agent's memory. Write it, and each finding the moment it is known, in a rule, a skill, `ALEGRESTACK.md` or the tracker.
- When Jorge gives a new way of working, the session edits the owning file in the same turn and says so in one line.

## Subagents and tokens

- Every brief starts with `Read <absolute $ALEGRESTACK>/worker.md before anything else.`, then the task. A session whose task opens with that line is a helper: `worker.md` and its brief are its rules, whatever else loaded at its start.
- One session carries one piece of work. Searches, sweeps, reviews and device driving go to subagents. Read narrow: search first, then the lines needed.
- Use the model-pinned roles in `$ALEGRESTACK/agents/`: worker, reviewer, scout and verifier. If the host lacks the role, start fresh with its model selected.
- Independent subagents run in parallel. A retry goes to a fresh subagent with the original brief and the prior report.
- Subagents never commit, stash, reset, switch branches or push. The session reads each diff.

## Two vendors (Jorge, 2026-12-06)

The other vendor is the provider that does not lead the session: Codex for a Claude lead, Claude for a Codex lead. The route: `$ALEGRESTACK/skills/second-opinion/SKILL.md`.

- Every independent reader comes from the other vendor: the plan challenge, the code review, the verification reader, a judge. A same-vendor reader is the fallback only when the other is down, and the record says so.
- Work with more than one good answer needs twins: an Opus helper and a Sol helper get the same brief independently. Each reviews the other’s answer before the lead compares them. Use this for research, designs, spec drafts and stalled diagnoses.
- Tiny changes and mechanical work get no twins. Their one reader still comes from the other vendor.

## Talking to Jorge

Every message follows `$ALEGRESTACK/skills/alegre-communication/SKILL.md`. The points it does not hold:

- Each claim has its evidence or a label: measured, inferred or guess. A check the session could run is run.
- Name the session in two or three plain words for what it does, never a ticket id, in the first turn and again when the work turns. Naming is a tool call, never just a decision: in T3 Code `t3_thread_update` with `action: "rename"`.

## The host and the machine

- Jorge works mostly in T3 Code, with Claude and Codex sessions side by side. How each step maps to T3's tools, and what each program lacks there: `$ALEGRESTACK/skills/next/references/t3.md`.
- The task list is the host's task or plan tool. Where the host has none (Claude in T3), it is `checklist.md` in the session's scratchpad folder; reread it after a compaction, and rebuild it from the ticket if it is gone.
- Long commands, stalls and waits: `$ALEGRESTACK/skills/next/SKILL.md`, "Long-running commands and stalls".
- Test suites start in parallel and use the machine. Device checks use one simulator or emulator at a time, shut down when done. An agent that makes no progress is stopped.

Adapted from PStack (Lauren Tan, MIT): skills/poteto-mode. See `$ALEGRESTACK/LICENSES/pstack.txt`.
