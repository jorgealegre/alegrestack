---
name: alegre-build
description: Design and implement a feature, bug fix or refactor in an enrolled project; use it while drafting the spec and again while writing the code.
---

# Build: design it in the spec, prove it in the code

For a visible change, follow `$ALEGRESTACK/playbooks/design.md`; its steps go into the task list. Read the project’s decisions and capture the affected journey before editing. Preserve the starting point for comparison. A new surface can start from a working sketch.

Before you plan or write code:

- Read the consuming root's `ALEGRESTACK.md` for the toolchain, the build commands and the skills it names for each area. Load the skills it names for the area you change (a platform or library skill) at plan time, before the spec, not after the code.
- Read the nearest project instructions and the current implementation.
- Before you choose a pattern, a configuration or an API, read the official documentation and the source for the exact version the project uses. Never code from memory of an older version. Search the web for current facts, and look for an existing tool or library before you build one. Cite on the ticket what you read and any deliberate departure from it.
- Write everything in English: code, identifiers, events, specs, tickets, docs and commits. Only the text a person reads in the product uses the product's locale, which the project's `ALEGRESTACK.md` names.
- Follow one real call from its entry point to the owner of the result. Name the writers, the stored values and the other readers of what will change. Background tasks and older saved data are callers too.

## Plan: the spec

1. Unless the change is Tiny (next's size table), run Ponytail in plan mode (`$ALEGRESTACK/skills/ponytail/SKILL.md`) in a fresh agent on the request and on the draft spec. Ask whether deleting a step, changing a default, reusing existing code or using the platform solves the whole request.
2. Shape the change by its kind, and follow the matching playbook in `$ALEGRESTACK/playbooks/`:
   - **Feature** (`feature.md`). Sketch one concrete input and its expected output or state change. Name where that state belongs, the rule that keeps it valid, and the interface a caller uses. Name the data shape first (`$ALEGRESTACK/principles/model-the-domain.md`): a state machine over scattered booleans, a table over branching, a typed model over repeated shape assumptions. Across a function or module boundary, run `$ALEGRESTACK/skills/architect/SKILL.md`. Try the interface at a real call site.
   - **Bug** (`bug-fix.md`). Run `$ALEGRESTACK/skills/diagnosing-bugs/SKILL.md`. Keep a small failing input or flow. Find where the actual behavior first leaves the expected behavior (`$ALEGRESTACK/principles/fix-root-causes.md`). If an external system decides the outcome, read its contract or run a safe observation against the supported target.
   - **Refactor** (`refactoring.md`). Pin the observable behavior at the public boundary before you move code. Name which callers and duplicate decisions disappear. For an interface change, migrate every caller and delete the old path in the same change (`$ALEGRESTACK/principles/migrate-callers-then-delete-legacy-apis.md`).
   - **Performance** (`perf-issue.md`). Measure before and after with `$ALEGRESTACK/skills/benchmark-checklist/SKILL.md`.
3. If the change touches callers, contracts, stored data or sync, run `$ALEGRESTACK/skills/blast-radius/SKILL.md`. Find the one fact the change is safe because of, and prove it by a run.
4. For typed code, derive boundary types from the owning schema. Model separate states as explicit variants and handle the unknown case at external boundaries (`$ALEGRESTACK/principles/type-system-discipline.md`, `$ALEGRESTACK/principles/boundary-discipline.md`). For TypeScript, also read `$ALEGRESTACK/skills/typescript-best-practices/SKILL.md`.
5. Remove before you add (`$ALEGRESTACK/principles/subtract-before-you-add.md`). If deleting a proposed wrapper makes the program easier to follow, leave the wrapper out. Prefer a type, a schema constraint or existing platform behavior that states the rule once. If a choice is cheap now and expensive later (a rename inside a migration you already write), take it now. Build nothing for a future that no ticket names.
6. Write the spec on the ticket in the project's vocabulary, with these sections:
   - **What**: who is affected, what happens today, and the intended result, in product words.
   - **Approach**: the smallest complete change, and the deciding tradeoff.
   - **Done when**: observable acceptance checks, one per line, including the detail that separates a polished result from one that only works (a canceled swipe keeps the title and the scroll position).
   - **Verify**: for each check, the command, test or real flow, and its surface. For what a person sees or touches, also the closest reference and which property of it matters.
   - **Not here**: what the change leaves out on purpose, and where each item went.
   - **Risks and blast radius**: the callers, data and contracts it reaches, and the compatibility or rollout constraint. If the change touches the project's security paths (its `ALEGRESTACK.md`), two lines on who could attack it and what they would get.
   - **Telemetry**: the event or metric that answers tomorrow's question about this change, or "nothing". The change ships it, and a test asserts it. Name the day someone reads it and the result that would make us keep, change or remove the change.
   - **Product calls**: every behavior a person will notice that the spec decides. Each one has Jorge's dated answer or is an open question. A behavior decided without his answer is a silent product call. Fix it before you ask for the go.
   A small reversible change can take one sentence per section.
7. If two designs survive with different consequences, compare real caller code or build a disposable prototype (`$ALEGRESTACK/playbooks/prototype.md`). For a contested design, use `$ALEGRESTACK/skills/arena/SKILL.md` or the planning challenge in alegre-review.
8. Walk `$ALEGRESTACK/skills/alegre-review/references/spec-checklist.md` against the draft before the design challenge.
9. Write the spec with `$ALEGRESTACK/skills/unslop/SKILL.md` and `$ALEGRESTACK/skills/technical-writing/SKILL.md`. Return to next for the plain summary and the go.

## Build: the code

For a change in what people see or do, read the step list on the ticket first (`$ALEGRESTACK/playbooks/design.md`). Production code waits until every step before Build is done or skipped with a reason, and Jorge's pick is recorded.

1. Work in the ticket's own worktree, made with the project's worktree helper. Never switch the main checkout or another session's checkout. Preserve uncommitted work that you did not write.
2. Start at a real entry point. Build the smallest vertical slice that reaches a visible result. Reuse the project's state owner and error conventions. Put each decision where the facts are known. Validate unfamiliar input at the boundary and keep normal reads simple.
3. Build a standard flow (sign-in, password reset, sessions, tokens, OAuth, webhooks) the way the industry does: a maintained library and the provider's documented pattern, checked against the OWASP Cheat Sheets. Write no security code by hand, and invent no scheme. Keep secrets out of the repository, logs, evidence, tickets and PR text. Log nothing sensitive: no secret, token, password or personal data.
4. Add a dependency only when the Ponytail ladder reaches that rung. Choose one that is industry standard and maintained. Pin the exact version everywhere (packages, images, CI actions); never a range or `latest`. Use the latest stable release, unless the ticket says why not. List each new dependency on the ticket with the reason. At hand-back, record its release dates, maintainers and license, and the result of the package manager's audit. Update an existing dependency as its own change, never as a side effect of other work.
5. Write a focused behavioral test when it can expose the defect or describe the new contract (`$ALEGRESTACK/skills/tdd/SKILL.md` when a cheap local test path exists; `$ALEGRESTACK/principles/test-behavior-not-implementation.md`). See the test fail first, make it pass, then simplify with the test running. For a bug, the failing test lands before the fix. For a nondeterministic or platform-specific defect, keep the original trace, measurement or device flow as part of the proof.
6. Build in small units that each end in a check (`$ALEGRESTACK/principles/sequence-verifiable-units.md`). Run a focused check on each slice before you stack the next one. Trace affected callers after each slice. If both old and new record shapes are supported, verify both. For a multistep write, consider interruption, retry and overlapping work (`$ALEGRESTACK/principles/make-operations-idempotent.md`). Commit each unit after its check passes, and stage only its paths. After a pull that merges, grep for conflict markers (`git grep -nE '^(<<<<<<<|>>>>>>>)'`) before you build again. Keep the diff to the ticket: an improvement outside it goes to the tracker or the hand-back as a proposal, never as a drive-by change.
7. Give every build and test command a timeout. Use the tool's timeout or the timed runner in [toolchains](references/toolchains.md). After about ten minutes without progress, say in one line what you wait on.
8. Before review, read the diff as a maintainer and tidy it. Name values for what they mean. Trace each suspect function to an entry point, and delete code that only dead code calls. Remove tagged debug lines. Inline a helper with one caller that only forwards (`$ALEGRESTACK/principles/minimize-reader-load.md`). Port an improvement to a shared helper to all its consumers and verify each.
9. Comments follow `$ALEGRESTACK/skills/no-comments/SKILL.md`, which wins over any project rule. Before review, run it on the change in a fresh agent and apply its report.
10. Run the project's build, its static checks and the focused tests. Then go to [verification](../alegre-verify/SKILL.md) for proof at the boundary where the claim could fail. If the proof would mean driving the app by hand through many steps, first add the scaffolding that [onboarding](../alegre-onboard/SKILL.md) (step 3) describes.
11. If the build departs from the spec, add a dated amended line to the spec before the PR opens, so the spec describes what ships. A product behavior Jorge has not answered is a question first, never an amendment.

For package updates, slow type checking and per-edit checks, use the [toolchain guide](references/toolchains.md).

## Checklist

- [ ] Project skills for the changed area loaded at plan time; official docs for the exact versions read and cited.
- [ ] Ponytail plan mode run in a fresh agent on the request and the draft spec, unless the change is Tiny.
- [ ] Playbook matched and its steps in the task list.
- [ ] For a change in what people see or do: the design step list is complete up to Build, with Jorge's pick, before production code.
- [ ] Architect run for a design across a boundary; blast-radius run for callers, contracts, stored data or sync; diagnosing-bugs run for a bug.
- [ ] Spec on the ticket: What, Approach, Done when, Verify, Not here, Risks, Telemetry, Product calls; no silent product call.
- [ ] Ticket worktree in use; main checkout untouched.
- [ ] Failing test or repro seen before the fix.
- [ ] Standard flows from a maintained library; no secret or sensitive value in the repository or logs.
- [ ] Each new dependency pinned exactly and listed on the ticket with the reason.
- [ ] Every build and test command ran with a timeout.
- [ ] No-comments run on the change and its report applied.
- [ ] Build, static checks and focused tests pass; spec amended for every departure.
