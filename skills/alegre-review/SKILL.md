---
name: alegre-review
description: Review a change independently against the accepted behavior and its maintainability, triage the findings, and leave the review record the merge guard reads; use it for a draft spec, a branch, a PR or an already-landed change.
---

# Review: one independent reader, and a record the merge reads

Use the same review in every enrolled project. Read the consuming root's `ALEGRESTACK.md` for the project's invariants, review defaults, ledger of misses, security paths, verification targets and release boundaries. Local checks, required approvals and release permissions still apply.

## 1. Choose the smallest review that answers the risk

| Moment | What runs |
| --- | --- |
| Draft spec | The planner walks [references/spec-checklist.md](references/spec-checklist.md), and every reader of the spec gets it. Ponytail in plan mode (`$ALEGRESTACK/skills/ponytail/SKILL.md`) for every size above Tiny (next's size table). If a design choice is expensive to unwind or rests on a consequential assumption, one independent challenge before the build (`$ALEGRESTACK/skills/interrogate/SKILL.md`). A routine, reversible change proceeds under the project's approval rules. |
| Before review | No-comments on the change (`$ALEGRESTACK/skills/no-comments/SKILL.md`), report applied. |
| Code ready | One reviewer independent of the author. It covers acceptance, simplicity, failure cases and fit with the whole system in one pass. The reader comes from the other vendor (`$ALEGRESTACK/skills/second-opinion/SKILL.md`); a same-vendor reader only when the other is down, labeled so in the record. |
| Code ready, and the change is over about 200 changed lines, adds a dependency or a new abstraction, or touches a file past 1,000 lines | Also Thermo-Nuclear (`$ALEGRESTACK/skills/thermo-nuclear/SKILL.md`) and Ponytail in change mode, each in its own fresh agent, in parallel with the main reviewer, never instead of it. |
| A distinct risk remains | Name the failure and why the current proof could miss it. Give a second reader that one question and the lens that fits it ([references/lenses.md](references/lenses.md)), or run interrogate on it. Two readers with the same question and the same assumptions buy little. |
| The change touches identity, access or the server (the project's security paths) | The security pass in section 5, before the record. |
| Findings fixed | Rerun the affected checks. Revisit the findings whose evidence the fix changed. A new head needs a review that covers it (section 6, step 3). A fix of a few lines that answers a finding word for word is checked by the session against that finding, and the record says so (section 6, step 3). A larger fix goes back to its reader: resumed where the route allows it, else a new reader given the findings and the fix diff only. A full fresh review only when the fix changes the design or passes about 100 changed lines. A third round on the same change stops the loop: run `$ALEGRESTACK/principles/attack-the-premise.md`. After it, only the must-fix findings ([triage](references/triage.md), step 5) block the merge, the review still covers the head, and the rest go on a ticket instead of another round, except a spec question that blocks the merge, which goes to Jorge as triage says. |

## 2. Brief the reviewer

Write the brief from [references/brief.md](references/brief.md). The essentials:

1. The first line is `Read <absolute $ALEGRESTACK>/worker.md before anything else.`
2. Write the diff and the spec into files in the scratchpad. The spec file holds the ticket's description, the approved spec, Jorge's dated answers and every amended line. Copy it; do not link it: reviewers have no tracker access.
3. Give the base and head commits, the affected callers, the evidence, the project's review defaults and its ledger of misses.
4. End with the read-only footer: no edits, no git, no builds, no tests, no device. Every finding names a file and line the reader opened, its class of bug and a concrete way to see it. "If you cannot point at the line and say what breaks, drop it." The answer opens with one line: `<n> findings` or `No issues.`
5. Ask for acceptance in this order: the hunk behind each Done-when check, or "missing"; each Approach item built, built differently, or not built; anything built that the spec did not ask for, and anything under Not here that was built anyway; spec gaps.
6. Zero findings is suspicious. The reviewer re-reads the change once, slower, and then names what it checked.

## 3. Start each reviewer

The main reader comes from the other vendor (`$ALEGRESTACK/skills/second-opinion/SKILL.md`). Lens readers and the same-vendor fallback start as `alegre-reviewer`; its definition sets the model and high effort (`$ALEGRESTACK/agents/`). For the planning challenge and for the second reader on a distinct risk, pass effort one step above high, never more: the cost rises steeply. (Jorge, 2026-11-20)

## 4. Triage the findings

Follow [references/triage.md](references/triage.md). The rules:

- If a reviewer fails, times out or returns nothing usable, run it once more. If it still returns nothing, the review is "incomplete", never "clean".
- Check every finding in the code: open the file, trace the path, prove it cheaply where you can. If you cannot show it, drop it and count it. The reviewer's severity is a hint. The session sets the bucket.
- Give each must-fix its own test, seen red on the unfixed code, then green.
- Fix the class, not the line. Search the change and its callers for the same pattern.
- Prefer the fix that deletes or narrows over one that adds a guard.
- A pre-existing problem becomes a ticket, not a fix in this change.
- A spec question is never fixed silently. Ask Jorge, or list it under the PR's open questions with your default, and amend the spec.
- If a finding's subject was also raised in an earlier PR's review, it is a repeat. In this PR, turn it into a line in the repository's code rules or a test (`$ALEGRESTACK/skills/correct/SKILL.md` picks the enforcer). The PR says "Rule added".

## 5. Run the security pass when the change needs one

When a change touches identity, access or the server, run a security pass before the record. The project's `ALEGRESTACK.md` names its security paths.

1. Say who would attack what: an anonymous caller, another account, a stolen token, a malicious input.
2. Try each attack against a local or test instance, with a disposable test or a request. Never assume a door is closed. Try it.
3. Write on the ticket what was attacked, how, and what the system answered.
4. A door that opened is a must-fix. Its test is the attack, seen to succeed before the fix and fail after it.

The security lens ([references/lenses.md](references/lenses.md), "Security") is the method for a reader. The pass is the session's, and it runs the attacks. The project's `ALEGRESTACK.md` says when a full penetration test runs, and what production may be touched.

## 6. Record the result

When the review passes (no must-fix open, findings settled, agreed checks green, required approvals given):

1. Read the head with the session's pull-request tool when it has one, else `gh pr view <pr> --json headRefOid -q .headRefOid`. Post with the same tool, else `gh`, as a PR comment, never a PR review: the merge guard reads comments only.
2. Post a PR comment whose first line is exactly `AlegreStack review: PASS <full head commit sha>`. The lines below it follow [references/triage.md](references/triage.md#the-review-record).
3. A new head needs a review that covers its change, and a new record for that head. One exception: a restack whose tree equals the reviewed head's (`git diff <reviewed sha> <new sha>` prints nothing) carries the review. Post a new record whose first line is `AlegreStack review: PASS <new head sha>`, with `Carries the review of <reviewed sha>: identical tree.` beneath it. Never post PASS for any other head the review did not read.
   A head whose only change since the reviewed one is a fix of a few lines that answers a finding word for word carries the review too: the session checks the fix against that finding and posts a new record with `Fix of <finding> checked by the session against <reviewed sha>.` beneath the first line.
4. On a route without a PR, put the same first line on the ticket, with the landed commit.

The merge guard reads this comment (alegre-deliver).

## The ledger of misses

The ledger lists the bugs that earlier reviews let through. Each line names the commit that brought the bug, the commit that fixed it, what broke, and the check that should have caught it. The project's `ALEGRESTACK.md` names its ledger.

- Give the ledger to every reader: the main reviewer, each lens and each second reader.
- When a change fixes a bug that an earlier review let through, add its line to the ledger. Then fix that check at its source: a lens, the brief, the spec checklist, or the reviewer's prompt.
- When you change the review method, a lens or a reviewer's prompt, replay the ledger first. A subagent runs the changed review on the bringing commit's diff (`git diff <sha>^ <sha>`, with the spec from its ticket) for two or three misses of the kind the change targets. It reports whether each is now caught. A change that catches none of them has not earned its words. A change that loses a miss it caught before is reverted.

## Review outside a ticket

When Jorge asks for a review of a branch, a diff or landed work: pin the scope (the last commit before the change and the reviewed revision), confirm the delta holds the intended work, and run sections 2 to 4. Fix nothing without his word. List a repeated finding as a proposed rule. Report what held up by bucket, with locations, and what was dropped in one line. For a cleanup pass, look for restating comments, casts that bypass a type contract, and checks or catches that duplicate a proven boundary. Confirm the behavior and callers before you remove a guard, then rerun the affected checks.

## When Jorge wants to see the code

Write a narrative review only when he asks. Choose the one decision or risk worth his attention. Link the PR or revision. Walk from the input through the changed decision to the result a person sees. Point to the few lines and checks that establish it. Say what breaks if the assumption is wrong, what is unverified, and whether he must decide before merge. The session writes it from the diff and the evidence it holds, as one self-contained local HTML file where the project's `ALEGRESTACK.md` keeps evidence, and sends that file in chat. Never publish it as an artifact. No CI job, generator or published page makes it.

For an inline self-review of a PR, use the remote diff and head. Draft comments only where a short explanation of a consequential choice helps a reader. Preview them unless Jorge already authorized posting. Before an authorized post, recheck the head and remap anchors if it changed.

## Checklist

- [ ] Ponytail plan mode ran on the draft spec, unless the change is Tiny; interrogate ran on an expensive or consequential design.
- [ ] No-comments ran on the change before review.
- [ ] One independent reviewer ran, briefed from references/brief.md, with the spec copied to a file.
- [ ] Thermo-Nuclear and Ponytail change mode ran when the change is over about 200 lines, adds a dependency or abstraction, or touches a file past 1,000 lines; or the reason they did not run is stated.
- [ ] Every finding checked in the code, or dropped and counted; a missing reviewer makes the result "incomplete".
- [ ] Each must-fix has its own test seen red; the class fixed, not the line; pre-existing problems ticketed.
- [ ] Repeated findings turned into a code rule or a test.
- [ ] Every reader got the ledger of misses; a miss this change fixed has its ledger line.
- [ ] Security pass written on the ticket when the change touched the project's security paths.
- [ ] `AlegreStack review: PASS <full head sha>` posted for the current head.
