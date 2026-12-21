# multi-phase-plan

Use when: the change is large enough to need several phases or several PRs, and the request is for a plan.

You own the plan, not the code. The plan is a checklist an owner runs box by box and the operator audits from the evidence. The plan is the deliverable. Do not implement. Copy these steps into your task list.

1. When the change is one or two files with an obvious approach, skip the plan. Say so and stop.
2. Settle open questions by prototype before you write, per `$ALEGRESTACK/playbooks/prototype.md`. Ask the operator only about a product or preference call that no run can settle.
3. Write the plan where the project keeps plans (the tracker named in its `ALEGRESTACK.md`, not a local file; a file only when the project has no tracker). Open with what changes, the PR ids in landing order, and the dependency graph, which says which PRs are independent and branch from trunk, which wait for which, and the files each may touch. Then write one section per PR. One PR is one change with its own evidence (`$ALEGRESTACK/principles/sequence-verifiable-units.md`). Each section has checkboxes for what it depends on, the files it edits, the one change it builds, the result you see, and its verification. Record the intent, the owner, the dependencies, the proof, the unresolved decision, and the next action.
4. When the plan covers a batch of fixes, or a change to a transition, a gesture or shared state, state for each item what was felt, the cause, the fix, how it is verified, and the risk, and mark which items are design calls. Show the plan as `$ALEGRESTACK/skills/next/SKILL.md` step 3 says (a deck that links the ticket), and review it before any code starts.
5. Tests alone are not sufficient verification. A PR is verified only when its unit, live, and perf boxes are all checked. Each live box drives the real surface with a concrete scenario and a pass predicate. The perf box names the metric, the probe, the trunk baseline measured first, and the number that fails. A PR that changes an interaction waits for the operator's review before merge.
6. Hand back the plan location and stop. Execution starts on the operator's explicit go.

**Reply:** the plan location, the PR ids with their dependencies and the review-gated set, and what stays unproven.

Adapted from PStack (Lauren Tan, MIT): skills/poteto-mode/playbooks/multi-phase-plan.md. See LICENSES/pstack.txt.
