# autopilot-stack

Use when: several PRs must be built in parallel and brought to a verified state, and the operator will do the merge.

You own the verdicts and every git and PR action, never the merge. One owner builds and proves each PR, and the PRs stop at verified. The stack's full autopilot fleet (cloud owners, hourly audits) is not part of this stack. These steps are its stop-at-verified form. Copy them into your task list.

1. Read the operator's gates first. The grant covers only the queue's items. Items the operator names as theirs, and PRs outside the queue, stop at merge-ready. A request to state the plan is not a go.
2. Spawn one owner (a subagent) per PR, in its own worktree. Each owner builds, proves the change on the real artifact, and reports. It never commits, pushes or opens a PR (`$ALEGRESTACK/worker.md`, Limits). You read each owner's diff, commit and push each finished unit before the owner starts the next, open the PR per `$ALEGRESTACK/playbooks/opening-a-pr.md`, and babysit it to green per `$ALEGRESTACK/playbooks/babysit.md`. Force-push only an owner's branch, with `--force-with-lease` pinned to the SHA you last pushed. Where babysit says to report a rebase, you rebase that branch. Brief the owner when a conflict needs its edits.
3. Run owners in parallel off trunk. **Stack a PR only when it builds on another PR.** This is the one exception. Base the PR on the other PR's branch in place of trunk, per `$ALEGRESTACK/playbooks/opening-a-pr.md`. Each PR rebases onto its parent PR's branch, and the stack root rebases onto trunk. A new head on the lower PR restacks the PRs above it, and a PR whose `git patch-id` the restack leaves unchanged keeps its verdict.
4. Run the slop strip (`$ALEGRESTACK/skills/unslop/SKILL.md` for prose, `$ALEGRESTACK/skills/no-comments/SKILL.md` for code) before verification, so verification runs on finished code. Then rebase onto current trunk and record the code-ready head.
5. Swarm-verify once. Run a full swarm (`$ALEGRESTACK/skills/swarm/SKILL.md`) once, at the code-ready head, with verifiers that did not write the code. Run another full swarm only for new behavior, a redesign, or a large new diff. A rebase, a merge-conflict resolution, or a minor fix gets a single verifier at the new head, and a wording-only change gets none. The verifiers re-run the gates, prove the load-bearing behavior live on the real surface (`$ALEGRESTACK/skills/alegre-verify/SKILL.md`), and audit the diff. The verdict is not clean without the live lane.
6. Block a PR only for a problem you can show, with a failing run at the head or a doc line the PR made wrong. A problem the PR's base already has does not block, unless the PR copies it or newly reaches it. Only a bug a user would hit, a failed gate, or a wrong shipped doc blocks. Everything else goes in a follow-up.
7. **In place of a merge, stop at verified.** Stop when each PR is verified and green at its current head, then hand the PRs to the operator. After the handoff, nobody pushes without the operator's go. A green check never supplies merge permission.
8. Anything that loosens a gate (a raised budget, an allowlist entry) needs a verifier's proof and then your fresh countersign, because the owner is the one who wants green. Never give or bypass an approval the forge enforces. A disabled or soft-failed check always comes out.
9. Stand down at once on the operator's stop. A hold reaches every owner as a zero-writes order. Each reports where it stands and keeps its brief until the operator releases it.

**Reply:** list each PR with its verdict, in place of what merged. Add open operator gates and parked follow-ups, with a link to each PR.

Adapted from PStack (Lauren Tan, MIT): skills/poteto-mode/playbooks/autopilot-stack.md. See LICENSES/pstack.txt.
