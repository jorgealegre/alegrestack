---
name: next
description: The entry point for all work in an enrolled project; use it for any request to change code, docs or configuration, including plain asks such as 'what should we work on', 'fix X' or 'let's do Y', and carry the work from intake through spec, build, verification, review, delivery and close (quick questions and read-only answers do not need it).
---

# Next: every change, from the ask to the close

`$ALEGRESTACK` is the stack checkout. The session-start hook prints its absolute path. Without the hook, it is `.alegrestack` at the consuming Git root.

## How this skill works

- At intake, copy the eight steps below and the closing checklist into the session's task list. The task list is the host's task or plan tool or, where it has none, a checklist file (`$ALEGRESTACK/START.md`, "The host and the machine"). Mirror the eight steps on the ticket too, ticked at the end of each step, so a lost list can be rebuilt.
- At each step, read the named stage skill by its path, then copy that skill's `## Checklist` into the task list. A skipped step then shows as an open item.
- When Jorge asks for something, put it on the task list at once. When the ask is bigger than the turn, put it on its ticket too. Nothing he asks is lost.
- One session carries one piece of work from the ask to the merge. Give searches, reviews and mechanical work to subagents inside it. Start a new session only for separate work that Jorge would follow on its own.

## When this skill applies

It applies to every change to code, docs, configuration, rules or skills in an enrolled project, and to "what should we work on". A quick question, an explanation or a read-only look does not need it. When a question turns into a change, start at step 1.

## Two modes

- **Interactive:** Jorge asked for the work in this session or named the ticket. Questions go to him, and the work waits for his answer.
- **Autonomous:** Jorge sent the work off, or a scheduled run started it. If a question has a safe, reversible default, take the default and write it on the ticket. If it has none, park the ticket: put the question at the top of the ticket, mark it the way the project's `ALEGRESTACK.md` says, and pick another ticket.
- In both modes, these decisions are Jorge's: the go on a spec where the project's rule asks for one, new scope, product calls, production writes, and anything unforeseen that has no safe default. Everything else is the session's call.
- **Security updates are the session's call** (Jorge, 2026-12-05: "even if it's just developer tools … if it doesn't change anything about how they work in terms of product, I would go ahead and update them"). An update that closes a published advisory, stays inside the major version in use (a lockfile refresh, a patch or minor bump, an override moved up) and changes nothing people use is a Tiny change, development tools included: no question to Jorge, no spec beyond the ticket's one line, the project's build, tests and lint green, delivered by the project's route, and one plain line in the close. It is not "a new dependency" on the risk list. A new major version, a package swap, a needed code change or a check that fails after the update makes it ordinary work on its ticket. The daily sitrep makes these updates itself.

## 1. Start

1. Settle which product the work is for, and name it in the first reply. Everything below happens in that product's folder. When the ask is about another product than this folder's, say so before any work, and move the work to that product's folder or session.
2. Where the project's `ALEGRESTACK.md` lets pointer moves go straight to `main`, run `alegrestack propagate <consuming Git root>` (from the master clone, `bin/alegrestack`, when the command is not on the PATH). It moves the project's pin to the stack's published `main`, commits only the pin, its skill links and the AGENTS.md block, and pushes them. If it skips the project, its line says why: a local skill with a shared skill's name means the "Migrate existing skills" step of `$ALEGRESTACK/skills/alegre-onboard/SKILL.md`, then run it again. Any other skip (offline, local changes to the pin) is said in one line, and the work goes on with the current pin. Elsewhere, run `alegrestack sync` and deliver the pin the way the project delivers configuration. In the stack's own repository, skip this step.
3. Read the root `ALEGRESTACK.md` and the project's agent instructions. If the settings are absent or blank, read `$ALEGRESTACK/skills/alegre-onboard/SKILL.md` now ([onboarding](../alegre-onboard/SKILL.md)).
4. Name the session as START.md says ("Talking to Jorge"), with the rename tool, in the first turn.
5. If Jorge comes back to a long session or asks "where are we?", run `$ALEGRESTACK/skills/ketchup/SKILL.md` before anything else. If you resume work that another session started, follow `$ALEGRESTACK/playbooks/session-pickup.md`.

## 2. Intake: one ticket owns the work

Read `$ALEGRESTACK/skills/alegre-linear/SKILL.md` now when the tracker is Linear ([Linear](../alegre-linear/SKILL.md)). For another tracker, use the procedure in `ALEGRESTACK.md`. Copy the checklist.

1. For "what should we work on", read the queue, the open PRs and the working-tree state. Rank work in flight first (an open must-fix, a half-built ticket, a Watch ticket whose date has come), then what unblocks the most, then the project's order and priority (its `ALEGRESTACK.md`). Leave out a ticket that another running session owns. Leave out a ticket that waits on Jorge's decision, unless it carries his dated answer. Interactive: offer two or three candidates in plain words, your pick first. Autonomous: take the top one and say so.
2. If the ask is not in the tracker, search for it first. If no ticket owns it, create one: a small, plain title that names the result, and Jorge's words as the source. Then carry on. Do not ask permission to file it.
3. Ask whether Jorge would do this at all and whether it serves the current goal. If it looks like scope creep, say so plainly and recommend leaving it out. Then name at most one improvement that would make this ticket's result clearly better: what a person gains and what it costs. It goes into the spec before the build only when it finishes the ticket's agreed outcome, fits the size, and changes no behavior a person notices beyond what Jorge agreed. Anything else is a product call: a question to Jorge (grilling) or, in autonomous mode, a new ticket offered in one line.
4. Bundle into this work only tickets that already exist and that touch what this work already changes. Name each one in the commits. If an idea has no ticket, propose it and leave it out. New scope found later is a new ticket.
5. If the ticket was written more than two weeks ago, check its claim against main before you plan. A later change may have fixed it or changed its premise.
6. Read the `## Baseline` lines of the project's `ALEGRESTACK.md`, whether or not a hook named them. Any item that is absent, or is not proven as "The baseline" defines it, is a gap: close the gaps now, before this ticket (`$ALEGRESTACK/skills/alegre-onboard/SKILL.md`). This ticket keeps Jorge's ask and is next, in the same session. Go straight on when the ticket itself closes a gap, is a bug hurting people now, is work Jorge says cannot wait, or is a scheduled run's own job.
7. Move the ticket to its in-progress state the moment it is picked.

## 3. Plan: the smallest complete change, on paper, before code

Read `$ALEGRESTACK/skills/alegre-build/SKILL.md` now ([build](../alegre-build/SKILL.md)) and copy its checklist. Its Plan part governs this step.

1. Restate the goal and the smallest change that meets it (`$ALEGRESTACK/skills/in-your-own-words/SKILL.md`). Set the size from the ticket and the code ("Size" below), and, where the project gates (its `ALEGRESTACK.md` names `Gate paths`), record it: `alegrestack stage <ticket> intake --size <size>` (again whenever the size changes; after a `done` it starts fresh). The hook records each stage itself and answers with the result. Until `grilled`, it holds this session's launches of the other vendor; until the size's stages are in, it holds source edits and helpers that build. `alegrestack stage` alone says what is owed. Elsewhere the command records nothing and says so.
2. Plan from three sides: the product call (what a person gains, and what the change leaves out), the user stories (each role, each screen size), and the edge cases. Put what they decide in the spec.
3. Unless the change is Tiny (the size table below), run Ponytail in plan mode (`$ALEGRESTACK/skills/ponytail/SKILL.md`) in a fresh agent, first on the request and again on the draft spec.
4. Match the task to a playbook (`$ALEGRESTACK/playbooks/README.md`). Copy its steps into the task list. If no playbook fits, or the work is large or cross-cutting, use `$ALEGRESTACK/skills/figure-it-out/SKILL.md`.
5. Load the skill for each moment that applies:
   - A change in what people see or do: `$ALEGRESTACK/playbooks/design.md`. Copy its steps into the task list and its step list onto the ticket.
   - A design across a function or module boundary: `$ALEGRESTACK/skills/architect/SKILL.md`.
   - A change that touches callers, contracts, stored data or sync: `$ALEGRESTACK/skills/blast-radius/SKILL.md`.
   - A bug: `$ALEGRESTACK/skills/diagnosing-bugs/SKILL.md`.
   - A choice that a run can settle: `$ALEGRESTACK/playbooks/prototype.md`, not a question.
6. For any question to Jorge, use `$ALEGRESTACK/skills/grilling/SKILL.md`. Ask early, before the build, every independent question at once, each with your recommendation. Ask only what a product owner decides. Do not ask what the code or a measurement answers. Once every question has Jorge's answer (autonomous: its default on the ticket), run `alegrestack stage <ticket> grilled --answers "<ref>"`. The reference says where the answers are: his message, the ticket comment, or the ticket comment that records each default. A design's requirements need Jorge's own answer, never a default: he confirms them before any screen (`$ALEGRESTACK/playbooks/design.md`, step 1). The twins, the challenge and every other-vendor reader come after it, before the build. When Jorge says go without the grilling, record his words instead: `alegrestack stage <ticket> waived --by jorge --why "<his words>"`.
7. Write the spec on the ticket with the sections that alegre-build lists, as deep as the size says. Every behavior a person will notice needs Jorge's dated answer or an open question. A silent product call is a spec defect. For a batch of fixes, or a change to a transition, a gesture or shared state, add the per-item plan of `$ALEGRESTACK/playbooks/multi-phase-plan.md` step 4 and review it before code.
8. At Risky, run the design as twins using [second-opinion](../second-opinion/SKILL.md). In a gated project, record four distinct references with `alegrestack stage <ticket> twinned --opus-proposal "<Opus proposal ref>" --sol-proposal "<Sol proposal ref>" --opus-critique "<Opus critique of Sol ref>" --sol-critique "<Sol critique of Opus ref>"`. When the work has one good answer, run `alegrestack stage <ticket> twinned --no-twins "<why>"`.
   If the design is expensive to unwind or rests on a consequential assumption, get an independent challenge before the build. Follow `$ALEGRESTACK/skills/interrogate/SKILL.md` and the Draft spec row of [review](../alegre-review/SKILL.md). At Normal and Risky, run `alegrestack stage <ticket> challenged` after the challenge. At Normal with nothing expensive to unwind, write that reason in the spec before recording `challenged`.
9. Read `$ALEGRESTACK/skills/alegre-communication/SKILL.md` now ([communication](../alegre-communication/SKILL.md)). Present the spec as a plain summary in the message itself, as that skill says. If the plan is too big for the summary, show it as a deck that links the ticket: one idea per slide, a visual on each. The plan text stays on the ticket. Write a local HTML page only when Jorge asks for one. Follow the project's spec-approval rule. Where it asks for Jorge's go, stop until he says go.

### Size: ceremony follows risk

Set the size twice, without asking: at the plan, from the ticket and the code (when torn, take the bigger), and at review, from the actual diff, which wins. Any risk path makes the change Risky. The project's `ALEGRESTACK.md` lists its risk paths. Where it lists none, treat these as risk paths: sign-in and permissions, stored data and its schema, sync, money, dates and cutoffs, deploy tooling, a new public route and a new dependency. Otherwise the size of the diff decides. Size the process to the product's stage and scale, which the project's `ALEGRESTACK.md` states, not to what a reviewer could find. The final message states the final size and why, in one line.

| | Tiny | Small | Normal | Risky |
|---|---|---|---|---|
| What | A bug fix, a copy line, a style or a test fix, on no risk path | One screen or one rule, no data change, no risk path | Behavior inside an agreed design | A risk path, production data, anything that leaves the system, or a design call (a data model, a module, an integration, a screen's shape) |
| Grilling | none | yes | yes | yes |
| Ponytail plan mode | none | yes | yes | yes |
| Spec | one line on the ticket: what changes and how it is checked | What, Approach, Done when, Verify | every section | every section, with two approaches weighed |
| Design challenge | none | none | only when expensive to unwind | interrogate |
| Arena | only when Jorge asks | only when Jorge asks | only when Jorge asks | when the code admits several valid shapes, or Jorge asks |
| Code review | as alegre-review says | as alegre-review says | as alegre-review says | plus a second reader per named risk |
| Other vendor (START.md, "Two vendors") | the code reviewer | the code reviewer | the code reviewer; twins for research or a design (for what people see, a New one in `$ALEGRESTACK/playbooks/design.md`) | twins for the design, the challenge, the code reviewer, a reader per named risk |
| Verify | the focused tests, and the screen if one changed | as the spec says | as the spec says | as the spec says, on every surface, edge cases walked |

Whether a size needs Jorge's go is the project's spec-approval rule.

## 4. Build

For a change in what people see or do, finish the design playbook's steps before Build first. Read `$ALEGRESTACK/skills/alegre-build/SKILL.md` again for its Build part and work through the rest of its checklist. Where the project gates, source edits start once `alegrestack stage` says they are open, in the checkout or the ticket's worktree alike. Work in the ticket's own worktree. When the change has screens, check the first one or two against the spec's reference and the properties it names (alegre-verify's self-check; a throwaway prototype skips it) and show them to Jorge as soon as they pass, and ask what he thinks before you build the rest. In autonomous mode, leave them ready to see and say so. Run `$ALEGRESTACK/skills/no-comments/SKILL.md` on the change before review.

## 5. Verify

Read `$ALEGRESTACK/skills/alegre-verify/SKILL.md` now ([verify](../alegre-verify/SKILL.md)) and copy its checklist. Prove each Done-when check on the surface where it could fail.

## 6. Review

Read `$ALEGRESTACK/skills/alegre-review/SKILL.md` now ([review](../alegre-review/SKILL.md)) and copy its checklist. One independent reviewer reads the change. When it passes on a PR, the session posts the review record that the merge guard reads.

## 7. Deliver

Read `$ALEGRESTACK/skills/alegre-deliver/SKILL.md` now ([deliver](../alegre-deliver/SKILL.md)) and copy its checklist. When the review covers the head and the checks are green, merge through the project's route without asking, where the project lets the session merge. Then clean up on your own.

## 8. Close

Work through the closing checklist below. Then write the final message as alegre-communication says.

## Long-running commands and stalls

- Give every long-running command a timeout: builds, test suites, installs, deploys, device sessions and waits. Use the tool's timeout or the project's timed runner. Choose the limit from observed timings.
- Run a long job in the background and wait on it with the host's monitor tool, not a polling loop.
- After about ten minutes without progress, say in one line what the session waits on.
- If a subagent makes no progress (no new output, or the same failure again), stop it. Give a fresh agent the original brief, or do the step another way, and say so in one line.

## A long session

Every step rereads the whole conversation, so a long one costs more and misses details.

- **Save without being asked** (Jorge, 2026-12-28). At the end of each step, and whenever the context reminder fires, write to the ticket (no ticket: `checklist.md` in the scratchpad) what a fresh reader needs: the goal, what is decided and by whom, what is done with its proof, what is open, the next action, and the branch, worktree and files in use. It names the time and the last message from Jorge it covers. Every open ask from Jorge is in it, in his words.
- **Say when to compact.** Past about 250k tokens, when a step has just ended, nothing runs in the background and the save is written, add one line to the message you were sending anyway: "Good moment to compact: everything is saved on <ticket>." Say it once per step, never mid-step and never as a question the work waits on. Jorge decides.
- **After a compaction,** read the save, then everything Jorge said after the message it covers and the live task list. His newest word wins, then the save, then the summary. Correct the save before the next action.

## Subagents, several tickets, and work Jorge sends off

Read [references/delegation.md](references/delegation.md) before you start a subagent or take on more than one ticket. In short:

- The first line of every brief is `Read <absolute $ALEGRESTACK>/worker.md before anything else.`
- Subagents never switch branches, stash, reset, commit or push. The session owns the branch and the decisions.
- Fan-out uses `$ALEGRESTACK/skills/swarm/SKILL.md`. A bakeoff between designs uses `$ALEGRESTACK/skills/arena/SKILL.md`.
- Work that Jorge sends off runs to the end, as that file's "Run work that Jorge sends off" says.
- A new deliverable that Jorge would follow on its own gets its own ticket and a one-line offer of its own session, instead of growing this one: a session that carried three deliverables reached about 700k of context.
- When Jorge asks for a pause, follow `$ALEGRESTACK/playbooks/pause-safely.md`.

## When Jorge interrupts or changes direction

Treat a follow-up, question or correction as an addition to the active task, unless Jorge pauses, cancels or replaces it. Answer the immediate question. Then reconcile the new direction with the ticket, the task list, delegated work and the finish condition. Pass a correction to the affected workers. Resume the earlier work, including its remaining checks. Before the close, compare the original request and every later decision with what shipped. In a long session, or one where Jorge dictates, do that comparison also before each design he is shown and before each build that goes to testers: a scout extracts Jorge's own messages from the transcript, dictated ones included, and checks each ask against what he will see. Five asks were lost from long dictated messages in one week of 2026-12.

## Learn from the session

- At the close, run `$ALEGRESTACK/skills/reflect/SKILL.md`. It holds the retro, the enforcement ladder and where each lesson lands.
- If Jorge corrects something that a rule already says, the rule failed. Run `$ALEGRESTACK/skills/correct/SKILL.md`.

## Lessons

- 2026-12-01 · Never advise deleting an app, an account or data, on any person's device, before knowing what that device holds that exists nowhere else, and saying so. Data that lives only on a device is gone after a reinstall or reset, and a server copy cannot be counted on. Read the state first; a destructive step is the last option and comes with what it destroys.
- 2026-11-30 · "Less ceremony" from Jorge shrinks the spec and the number of rounds. It never removes the design challenge on a risk path. A change that looks small but touches how concurrent writes meet is still a risk path: a wrong design found in review costs several rounds, and one challenge before code catches it.
- 2026-11-30 · After a compaction, the closing check "every ask is done, on a ticket, or named as open" is run by a scout that extracts Jorge's typed messages from the transcript and checks each against the code, the rules and the tracker. The summary is not the record: a compaction drops asks without saying so.
- 2026-11-30 · Before a watch loop goes to the background, run its command once and match on the real status line. A loop that read the tail of a tool's output waited an hour on an update notice printed after the result.

## Closing checklist

- [ ] Tracker state read back after the last write: state, links and evidence match what shipped.
- [ ] Ticket worktree removed (with its simulator, where it has one); merged branches deleted; checkouts on main.
- [ ] Security pass written on the ticket when the change touched the project's security paths (`ALEGRESTACK.md`): what was attacked, how, and what the system answered. (`$ALEGRESTACK/skills/alegre-review/SKILL.md`, section 5)
- [ ] Reflect run (`$ALEGRESTACK/skills/reflect/SKILL.md`) and each lesson landed, or "no lesson" said.
- [ ] Final size and why, in one line of the final message.
- [ ] Session-cost line in the final message: `~/.claude/bin/session-cost` on Claude, `alegrestack cost <session id>` on Codex ([t3.md](references/t3.md)).
- [ ] Submodule pointers moved in the parent, where the project has submodules.
- [ ] Every Watch ticket of this product whose date has come read in this session, then closed or given a new date and wake-up (alegre-deliver, "Read the number"); a scheduled run leaves them.
- [ ] A change that shipped a metric has its follow-up ticket with a reader and a wake-up (alegre-deliver, "Read the number").
- [ ] Every ask from Jorge in this session is done, on a ticket, or named as open.
- [ ] No breadcrumbs left: the scratch files and notes this session made and no longer needs are gone, and the diff passed `$ALEGRESTACK/skills/no-comments/SKILL.md`; the ticket and the history hold what happened (Jorge, 2026-12-14).
- [ ] Final message written as alegre-communication says: it stands alone and is not only in the app's next-step box.
