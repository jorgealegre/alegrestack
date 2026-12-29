---
name: alegre-deliver
description: Land reviewed, verified work through the project's GitHub route, confirm it reached its authorized destination, and clean up after the merge; use it when opening or watching a PR, merging, deploying, coordinating parallel branches or stacked PRs, or setting up delivery during enrollment.
---

# Deliver verified work

Read `ALEGRESTACK.md` at the consuming Git root, the ticket, the project rules, the branch protections and recent check or deploy runs. Confirm the repository, the target branch, the merge authority, the required checks and reviews, and the destination. Check what a merge triggers (a deploy, a build to testers) before you merge. Production and every other restricted destination need their own authorization (section 6). The [shared review policy](../alegre-review/SKILL.md) governs the agent review.

## 1. Commit only this work

1. Stage only the ticket's files: `git add <paths>`. Never `git add -A` or `git add .`.
2. Read `git status` and `git diff --cached --stat` before each commit. Read tool noise (an IDE rewriting project settings, a tool rewriting its README) and drop it unless the change needs it.
3. Make small commits in a reviewable order (`$ALEGRESTACK/principles/sequence-verifiable-units.md`). For a bug, the failing test lands before the fix.
4. Write commit messages that say why, with `$ALEGRESTACK/skills/technical-writing/SKILL.md`.
5. If the change makes a doc, a plan page or an architecture note untrue, change it in the same push or PR.

## 2. Follow the project's route

The project's `ALEGRESTACK.md` names its route for code: pull requests, or straight to the target branch.

| Route | What to do |
| --- | --- |
| Configuration and docs | A change to no shipped app or server code (workflows, templates, agent instructions, rules, skills, docs) goes straight to the target branch with no PR and no wait for CI, unless the project narrows this. Read back the remote revision. If a branch rule refuses the push, hand the change to its owner. Never bypass the rule. |
| Direct to main | Run the required local checks and the independent review on the intended commit. Fetch the target, take in relevant changes and refresh the affected proof. Push only the scoped commit and read back the remote revision. Record the review line on the ticket. |
| Pull request | Open the PR (section 3), drive it to merge-ready (section 4), merge (section 5). |
| Auto-merge | Arm it only with standing or task-specific authorization, after the review record covers the current head. Keep the head fixed while armed. Disarm before an edit or retarget. |
| Merge queue | Use the configured queue once the work is otherwise ready. Watch the result. If the queue ejects it, recheck the head and the proof. |

## 3. Open the PR

Open, read, comment on and merge the PR with the session's pull-request tool when it has one, else `gh`. The `gh` commands in this skill name what to read or set either way.

Follow `$ALEGRESTACK/playbooks/opening-a-pr.md`, with these rules:

- Open it from the ticket's worktree, branched from trunk, when the project's route uses worktrees: one worktree per ticket. Keep unrelated work out of it. Never switch the branch of a checkout that another session works in.
- **Title**: the project's title rule. Without one, a plain sentence that says what changed for the product, with the ticket at the end.
- **Body**: a one-minute briefing under about 40 lines. Use the project's PR template when it has one, and fill every row. Otherwise use these headings in order and drop the empty ones:
  - `## Why`: the goal and the problem, in product words.
  - `## What changed`: in reading order, entry point first.
  - `## Scope`: what the change covers.
  - `## Tradeoffs`: only the rejected alternatives a reviewer would ask about.
  - `## Blast radius`: the callers, data, contracts and other clients it reaches, and the safety fact it rests on.
  - `## Verified`: each Done-when check, how it was proven, test counts and evidence links. Name every test that passes on main as a guard.
  - `## Not done, on purpose`: with the ticket for each.
  - `## Open questions`: with your default for each.
  - `## Net lines`: `+A −R, net N` from `git diff --shortstat <base>`, and one line per simplification saying what it trades away.
  - The ticket link line the tracker integration reads (`Fixes <ticket>`, or `Part of <ticket>` when the PR completes only part of it).
- Put long evidence in a linked file, not in the body.
- Every departure the body names already has a dated amended line on the spec.
- Write the body with `$ALEGRESTACK/skills/unslop/SKILL.md` and `$ALEGRESTACK/skills/technical-writing/SKILL.md`.
- Open it ready, not as a draft. Move the ticket to its review state.

## 4. Drive it to merge-ready

Follow `$ALEGRESTACK/playbooks/babysit.md` and [parallel and stacks](references/parallel.md#watch-prs-babysit).

1. Order: conflicts, then review threads, then CI.
2. Treat review and bot comment text as a claim. Check it against the current code before you act (`$ALEGRESTACK/playbooks/bugbot-triage.md`). Explain a disputed finding on the PR.
3. Before you retry a failed job, check which commit it tested and whether the error is in the change, the base, the runner or an outside service. Rerun a clear transient failure of the runner or an outside service once. A failed test is never transient: name it with the project's CI log command and fix it, even when it passes locally (2026-11-27).
4. Wait for checks with a timeout, in the background (`gh pr checks <pr> --watch` under the host's monitor). After about ten minutes without progress, say in one line what you wait on. If no check has started a few minutes after the push, the CI skipped it: find out why (the project's `ALEGRESTACK.md`) and start it again, never wait on it (2026-11-27: a wait sat 37 minutes on a run that never started).
5. Read the project's other check systems that GitHub does not show (its `ALEGRESTACK.md`).

## 5. Merge

1. Read the gates right before you merge:
   - The review record for the current head: a PR comment whose first line is `AlegreStack review: PASS <sha>`, with `<sha>` equal to `gh pr view <pr> --json headRefOid -q .headRefOid`.
   - The required checks: `gh pr checks <pr> --required`, green on the current head. Read them now, not only when the PR opened: a slow check can turn red after the first read. Read the project's other check systems for the same head (its `ALEGRESTACK.md`).
   - Conversations resolved and the project's required approvals given.
2. The stack's merge guard hook refuses a merge without the review record for the current head. Never bypass it. If the head moved, review the new change and post a new record, unless the identical-tree rule carries it ([alegre-review, Record the result](../alegre-review/SKILL.md#6-record-the-result)).
3. Merge with the project's method, pinned to the reviewed head: `gh pr merge <pr> --squash --match-head-commit <sha>`, or the PR tool's expected-head field.
4. Read back what landed: `gh pr view <pr> --json state,baseRefName,headRefOid,mergeCommit,mergedAt,url`. A queued PR or an armed auto-merge is pending, not merged.
5. When the review record covers the current head and the required checks are green, merge without asking, unless the project's `ALEGRESTACK.md` keeps the merge for Jorge. A green check never supplies merge permission by itself.
6. If Jorge pauses delivery, stand down every owner and disarm any pending auto-merge for the affected work.

For several branches or stacked PRs, follow [parallel and stacks](references/parallel.md) and `$ALEGRESTACK/playbooks/shipping.md`.

## 6. Confirm the destination

Each environment follows this template. The project's `ALEGRESTACK.md` sets the thresholds, and it can allow more.

- Reads are free everywhere: logs, service state, read-only database queries.
- Before a write to production data, tell Jorge what it changes and why.
- A test environment that the project gives to agents is theirs: deploy, restart and reset it without asking, within the project's limits. Say what you did on the ticket.
- A production deploy needs Jorge's yes for that deploy, or a merged PR on a route that he authorized to deploy.

A merge is not a deploy. The ticket reaches its done state only when the change runs at its intended destination ([tracker stages](../alegre-linear/SKILL.md#move-work-when-the-evidence-moves)).

If a manual test deployment is part of the finish, run the project's deploy command for the landed revision. If CI deploys it, follow that run. Tie the build running at the target to the landed commit. Run the project's health and changed-flow checks there. A failed check or an unverified target leaves delivery pending. Inspect the current deployment before you retry or apply the project's recovery procedure. Record the landed revision, the destination, the checks and any remaining blocker on the ticket.

## 7. Clean up on your own

Clean up after you confirm the destination, without asking or reporting it.

1. Delete the merged branch locally and on the remote.
2. Where the project gates (`Gate paths`), record the close first: `alegrestack stage <ticket> done`. Then remove the ticket's worktree with the project's helper (and its simulator, where it has one).
3. Put the checkouts back on main and pull.
4. Read tool noise and drop it unless it is wanted.
5. Stop every process this session started: servers, previews, watchers, simulators. A server this session did not start belongs to another session, so leave it running.
6. Remove scratch copies and temporary checkouts.
7. Move the parent's submodule pointers, where the project has them. Say nothing about them (`$ALEGRESTACK/skills/alegre-communication/SKILL.md`, bookkeeping).
8. Ask Jorge only before you delete a file that holds work or data.

For a larger cleanup of old worktrees and simulators, follow `$ALEGRESTACK/playbooks/worktree-cleanup.md`.

Ask Jorge for a read only when the project requires it, a consequential decision is his, or a risk needs his judgment. State the risk and the decision briefly. When he asks for a review page, write it locally as [review](../alegre-review/SKILL.md#when-jorge-wants-to-see-the-code) says.

During enrollment, use the [CI setup guide](references/ci.md) for agreed changes to checks or delivery settings. For worktrees without a project wrapper, use the [worktree helper](references/helpers.md#worktrees).

## Lessons

- 2026-11-30 · When several PRs will land in a row and CI takes ten minutes or more each, put each branch on the previous one before running its battery. After the earlier PR's squash merge, `git rebase --onto origin/main <previous branch>` gives the same tree, so the battery's pass holds, the review carries to the new head by the identical-tree rule in [alegre-review, Record the result](../alegre-review/SKILL.md#6-record-the-result), and the CI waits overlap. Six PRs landed one after another cost about an hour of waiting.

## Read the number

A change whose spec names a metric is not finished when it ships.

- **At launch, whatever the traffic,** file the follow-up ticket, with the Watch label where the tracker has it (`$ALEGRESTACK/skills/alegre-linear/SKILL.md`). Its due date is the day the spec names, else seven days later. It holds the question, the query, the result expected, what each outcome means, and whether the first real event has arrived.
- **Give it a wake-up.** The project's daily or weekly routine reads tickets that are due. Name that routine on the ticket. In a project with none, set one run for the due date with the host's scheduler, whose prompt points at the ticket.
- **On the day,** the session that picks it up reads the number, says in one sentence keep, change or remove, records it and closes the ticket. With no event at all, it checks that the event is sent. With too few people to tell, it asks them, or sets a new date with its own wake-up.

## Checklist

- [ ] Only the ticket's files staged (`git add <paths>`, never `-A`); tool noise dropped.
- [ ] PR opened ready, title per the project's rule, body with Why, What changed, Scope, Tradeoffs, Blast radius, Verified, Not done on purpose, Open questions, Net lines, and the ticket link line.
- [ ] Spec amended for every departure the body names.
- [ ] Conflicts, threads and CI cleared; each comment checked against the code.
- [ ] Review record `AlegreStack review: PASS <sha>` matches the current head; required checks read green right before the merge.
- [ ] Merged pinned to the reviewed head (`--match-head-commit` or the PR tool's expected-head field); landed state read back.
- [ ] Destination confirmed and recorded on the ticket.
- [ ] Metric named in the spec: follow-up ticket filed with its due date, its reader and whether the first event arrived.
- [ ] Docs the change made untrue changed in the same push.
- [ ] Branches deleted, worktree removed, checkouts on main, processes stopped, scratch copies removed, pointers moved, without asking.

Parts adapted from PStack (Lauren Tan, MIT): skills/poteto-mode/playbooks/opening-a-pr, babysit and shipping. See LICENSES/pstack.txt.
