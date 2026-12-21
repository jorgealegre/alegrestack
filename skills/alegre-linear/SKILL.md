---
name: alegre-linear
description: Create, reconcile, update and close Linear issues for an enrolled project that uses Linear; use it for intake (including filing a plain ask that has no ticket yet), backlog cleanup, recording decisions, and delivery evidence.
---

# Keep the project's Linear queue current

Read the consuming repository's root `ALEGRESTACK.md` and its linked tracker rules. The project chooses the tracker, workspace, team, project routing, required fields, status meanings, and when work is complete. Use the configured alternative when the project selects another tracker. If it has no tracker, use the agreed local record or task brief. An absent tracker setting never makes Linear the default. The tracker is the record for plans, specs, research and decisions, unless the project's `ALEGRESTACK.md` names another place for one of them. Write each finding, decision and correction there the moment it is known, never only in chat.

Use the tracker connector the project's `ALEGRESTACK.md` names. Never use a `plugin:*:linear` server: it belongs to Jorge's employer. When the connector cannot do a thing, use the Linear GraphQL API. Read the API key from the path the project's `ALEGRESTACK.md` names straight into the request header (`-H "Authorization: $(tr -d '\n' < "$key_path")"`). Never print, log or commit the key. Verify the workspace's URL or ID and target team's key or ID before account-scoped work. Scope lists and searches to that team. If a tool returns cross-team results, discard them before using the results. Resolve ambiguous names to IDs in the configured team and confirm team membership on a referenced issue, project or document before updating it. If the connection points elsewhere or access is missing, report the limit and continue work that does not depend on it. Team and workflow provisioning, workspace-wide labels, and integrations belong to the project's explicitly authorized setup.

## Find the issue that owns the outcome

1. Read the source report or request and enough current code, behavior, and project decisions to check the premise. Record the affected surface or environment and distinguish what was observed from a suspected cause. A report or screenshot is intake until the behavior is confirmed to the degree needed for its next step.
2. Search the configured team with two or three different terms, including the user-facing symptom and the behavior or component. Include archived, completed, canceled and duplicate issues where the tool supports it. Read the strongest matches, their relations, and any relevant decision. Follow duplicates to their canonical issue. A closed match may be a regression or a superseded request. Check the revision and environment, then follow the project's reopen or linked follow-up practice.
3. Put useful new facts on the existing issue when it owns the same outcome. Preserve the source link and wording. For a true duplicate, transfer new evidence, link the canonical issue using the duplicate relation, and retain history. Create an issue for a distinct outcome only. A report spanning several modules can still have one observable finish. Split when outcomes can be accepted independently. Use a parent to hold a wider goal and map its future outcomes and open questions, detail only its next slice, and do not pre-split future ideas. Add a blocking relation only for a real prerequisite, and a related relation for context. A link in the body is not a dependency. File the pieces of a split as sub-issues of the parent. The first piece of an unknown mechanism is a spike with the Experiment label.

## File a plain ask

When Jorge asks for a change that no issue owns, file it and carry on. Do not ask permission to file it.

1. Search first, as below. If an issue owns the outcome, use it.
2. Otherwise create one in the configured team: a short, plain title that names the result in product words, with no jargon and no ticket ids. Quote Jorge's words as the source. Add the fields the project requires.
3. A small ask stays one small issue. Do not grow it into a plan.
4. Say what you filed in one line: the ticket as a link, with its project and priority, so a wrong guess is caught at once.
5. Move it to the in-progress state the moment work on it starts.

## Write a ticket someone can pick up

Use the project's fields and routing. Start with a short title in sentence case, with no emoji and no trailing period, that names the symptom or result. A bug title states what the person sees. A parked idea needs the problem, a one-line outcome and its source. Work ready to start includes these details:

- **What** names who is affected, what happens, and the intended result.
- **Done when** gives observable acceptance checks.
- **Verify** names the proportionate command, test, or real flow and its target where known. [Alegre Verify](../alegre-verify/SKILL.md) guides the proof.
- **Scope** records relevant limits, affected contracts, dependencies and the intended delivery destination. Link the controlling product or technical rule when it matters.
- **Source** links the original report or request. Quote consequential user wording accurately.

Record unresolved product choices as explicit questions and use the team's decision or planning state where available. A ticket that waits on a product question opens its description with **Decide:** and the question, and carries the Needs decision label. When Jorge answers, write the answer on the ticket and remove the label and the **Decide:** line. If the answer is a standing rule, add a line to the project's decisions record. Filling routine fields and reconciling verified facts can proceed within the authorized scope.

Set the fields:

- **Project**: exactly one, by the routing in the project's `ALEGRESTACK.md`. Use the current project ID when names repeat across teams.
- **Priority**: 1 to 4, never 0 (none). Urgent (1) is a live incident or data at risk now. High (2) is a bug in a core flow, or a keystone other tickets wait on. Medium (3) is the next agreed work. Low (4) is parked or optional.
- **Labels**: exactly one type label, Bug, Feature or Improvement. Add Experiment, Needs decision, Schema change or Watch only when it is true. Add the project's own labels by its rules. A label shared across teams in the workspace belongs to every team that uses it: never rename it, merge it, or change its meaning for one team.
- **Assignee**: the assignee rule in the project's `ALEGRESTACK.md`.
- **Milestone**: the project's milestone that the ticket serves, where it has one. Milestones name outcomes, never dates.
- **Estimates, cycles and due dates**: leave them empty. Only a Watch ticket gets a due date: the date to look again.

Put agreed changes to standing behavior in the project’s source of truth and link them from the issue. Keep the change-specific examples needed to build it; link the standing specification rather than copying it. Planning detail is not permission to implement an unresolved behavior.

Stop at value. Prefer a default, a deletion or an existing mechanism when it serves the outcome. Tooling work names the observed failure or repeated cost it removes and the evidence that finishes it. Security, money, access, isolation and replay safety stay real requirements, but no invented scenario justifies a framework.

## Move work when the evidence moves

Use the project's actual state names. Move the state, the assignee (by the project's rule) and the tracker project's state the moment the work moves. Fix a stale state when you see it. On an integration that moves issues automatically, use a non-closing link when a merge would precede the agreed finish.

| Stage | Evidence |
| --- | --- |
| Intake or backlog | A source and an outcome to consider. |
| Ready | Current premise, bounded scope, acceptance and verification, resolved product decisions, and satisfied prerequisites. |
| Implementation | Someone is actively building. Record the owner and working branch or change where applicable. |
| Review | A real review is open. Link the revision or artifact under review. |
| Landed or deployed | Confirm the target revision for a merge, and confirm the running revision and relevant checks for a deployment. Record intermediate milestones even when the tracker has no separate states. |
| Complete | All accepted outcomes are verified at the project’s intended destination. Keep a parent open while an accepted child remains. Green tests alone do not accept leftover work. |
| Canceled or duplicate | Preserve the history and record the reason or canonical issue. Cancel with a comment: why, in Jorge's words when he said it. Mark a duplicate with the duplicate relation, not by canceling. |

At handoff, write one hand-back comment per round. Open it with a dated bold label, because every comment shows Jorge's name. Use these parts and drop the empty ones: **Built** (what changed, the branch or revision), **Rejected** (what was tried and dropped, and why), **Evidence** (the checks observed with their counts, and the reached destination), **Impact that turned out true**, **Follow-ups** (the tickets filed), **Left out**. Name any remaining owner or blocker. The closing comment on the done state gives the commit, what was checked, what is not covered, and each Done-when item met or moved to a named ticket on Jorge's word.

Put the one to three most telling evidence items on the ticket, titled by what they show ([evidence upload](references/evidence-upload.md)). The originals stay where the project's `ALEGRESTACK.md` keeps evidence. When Jorge gives a verdict after a device round, write it on the ticket as a comment, in his words and dated, before any fix starts. A later reconciliation or status comment links the earlier comment, commit or artifact it rests on and never copies its text.

A tracker project reflects real activity. Move it to in progress when its first ticket starts, and to completed when its accepted scope is finished. Move it back when more work is accepted. Reconcile the owning project's state or milestone when evidence shows an agreed exit criterion is met. Post a project status update only when its state really changes: it starts, something reaches users, it stalls on a decision, or it finishes. Never post one on a calendar. Use [Alegre Deliver](../alegre-deliver/SKILL.md) for delivery proof. Resolve an intake integration's alert only when the affected environment runs the fix and the evidence supports it.

## Edit the current record

Read fresh before a write. Use targeted patches and field-level edits so unrelated text and labels survive. If the tool only accepts a complete body, merge with the fresh body, check for concurrent edits before saving, and read back the result, checking headings, links and untouched text. Recheck scoped fields and relations after a write. If a creation times out, search for the issue before retrying. Record review rounds and evidence in comments or linked artifacts so the description stays current. When a comment records an agreement or a change of scope, the same write rewrites the description to the current scope, so no reader walks the thread to learn it. Through the Linear connector, patch a document with `replace` (`old_string`, `new_string`) or `insert_before` (`anchor`, `text`), never patch JSON inside `content`; GraphQL `documentUpdate.content` is the whole Markdown body. Keep document, issue and project identities through a consolidation. Before a substantial rewrite of a document or description, keep the complete original outside the repository. Map each behavioral clause, condition, limit, exception and open choice to its new owner and compare meaning independently; matching link or entry counts is not proof. Restore a missing clause before accepting the rewrite.

For cleanup, reconcile the requested set in place. Fix facts in place without asking: a field the ticket's own text or the code settles, a stale state, a duplicate, a missing relation. Leave a short summary of what you fixed. Before you change a ticket's priority or project, ask Jorge: propose those changes in one table and apply them after his yes. Route unresolved decisions to their owner, and keep destructive changes subject to the project's explicit authorization. Never delete an issue, comment, attachment or document without that authorization.

## Checklist

- [ ] Workspace and team verified before the first write; results from other teams discarded.
- [ ] Searched with two or three terms before creating; a plain ask without an issue filed with a short, plain title.
- [ ] Ticket holds What, Done when, Verify, Scope and Source; open product choices written as questions under **Decide:**.
- [ ] One project, a priority from 1 to 4, one type label, the project's assignee rule; no estimate, cycle or due date outside Watch.
- [ ] Hand-back comment per round, dated; one to three telling evidence items on the ticket.
- [ ] State moved the moment the work moved (in progress at the pick, review when the PR opens, done when verified at the destination).
- [ ] Shared labels left unchanged for other teams.
- [ ] Every write read back: state, links, labels and untouched text.
