# Triage and the review record

The session triages. Reviewers only report.

## Triage

1. **Collect.** Put every reviewer's list into one: source, severity, location, what breaks, how to see it.
2. **Check what ran.** If a reviewer or lens failed, timed out or returned nothing usable, run it once more. If it still returns nothing, carry on with the others. The result is "incomplete", never "clean", and the record says which reader is missing.
3. **Merge duplicates.** Keep the most specific finding as the base and fold in what the others add. Record both sources. Two readers finding the same thing is a signal.
4. **Check each finding in the code.** Open the file at the location. Trace the path from where it is reached to where it breaks. Where it is cheap, prove it: a failing test, a query, the "how to see it" run by a subagent. If the code already handles it, the path cannot be reached, or the claim cannot be shown, drop it and count it.
5. **Classify** each surviving finding into one bucket. When torn between two, take the stricter.
   - **Must fix before merge**: wrong or lost data, a crash, a security hole, money wrong, a sync or migration that cannot be undone, a Done-when check the code does not meet, a broken house rule, a shared caller broken by this change.
   - **Should fix**: a real defect in a reachable case that is not one of the above; new logic with no test; an architecture note the diff made untrue.
   - **Noted**: real but not this ticket's: a pre-existing problem, minor style, a tradeoff the spec already chose.
   - **Spec question**: the spec is silent or wrong. Never fix it silently.
   Tag a finding that the spec review should have caught (a hole in the spec, not a slip in the build) as `spec-miss`. The retro reads those tags.
   Style and taste: what a written rule requires (an `AGENTS.md`, a design token, a glossary name, the product's copy rules) is a standard, and it stays. How a screen looks is product, and it stays. Drop a taste nit that no rule backs, and anything a linter could enforce. A taste nit that keeps coming back becomes a rule or a lint (step 7). A smell from the baseline is a should-fix only when it makes a real change harder. List taste, never fix it in this change. A change to a screen is Jorge's product call, never a review fix.
6. **Act.**
   - Prefer the fix that deletes or narrows over one that adds a guard. Take the smallest diff that closes the finding. Take the reviewer's "what can be removed" list as fixes when every Done-when check still holds. A simplification proves again what the removed code covered.
   - **Must fix**: write a test for it and see it fail on the unfixed code. Fix the class, not the line: search the change and its callers for the same pattern and fix each one. Then build, rerun the tests around the fix, and redo any evidence the fix can change. If the fixes changed more than a few lines, review the fixes' diff again.
   - **Should fix**: fix it when it is small and inside the spec. Otherwise leave it and give the reason in the PR.
   - **Noted**: a pre-existing problem becomes a ticket in the tracker, not a fix in this change. The rest is a line in the PR.
   - **Spec question**: if it blocks the merge, ask Jorge. Otherwise list it under the PR's open questions with your default.
   - **Amend the spec**: every fix, default or departure that changes what the spec says gets a dated amended line on the spec. A product behavior Jorge has not answered is a question first.
7. **Turn a repeat into a rule.** Read and post on PRs with the session's pull-request tool when it has one, else `gh`. Search the review records of the repository's recent PRs for the finding's subject. The search is a `gh` recipe:
   ```sh
   gh search prs --repo <owner>/<repo> --match comments "AlegreStack review" --limit 10 --json number,title
   ```
   Read the records of the last two PRs with fixed findings. If the same subject appears there, then in this PR the finding becomes a line in the repository's code rules or a test, verified like any fix. Use `$ALEGRESTACK/skills/correct/SKILL.md` to choose the enforcer: structure, then types or a lint whose error names the fix, then a test, then a written rule. It is not new scope. The record says "Rule added".
8. **Give every finding an outcome**: **fixed**, **rejected** (handled, unreachable or wrong), **intentional** (the spec chose it), **accepted** (Jorge took the risk, in his words) or **didn't matter** (real, too small, or a ticket). The outcomes per reader show which reader is noisy. When a changed head goes to a reader again, its brief lists the findings already rejected or intentional, each with its reason; the reader raises one again only with a new concrete case (another path, input or piece of evidence). A must-fix is never passed on as settled, and the reader still reads the whole change. A finding its reader calls a blocker is never marked **didn't matter** by the session: it is **fixed**, **rejected** with evidence, or **accepted**, which means Jorge read the risk and his words saying so are on the ticket. "Rare" or "small" is a reason to ask him, not an outcome.
9. **Check the branch again.** Confirm the checkout is still on the ticket's branch.

## The review record

Post it once the review passes as a PR comment, never a PR review (the merge guard reads comments only): the pull-request tool's reply with no thread, else `gh pr comment <pr> --body-file <file>`. Get the head from the same tool, else with `gh pr view <pr> --json headRefOid -q .headRefOid`. The first line is exact, because the merge guard matches it.

```
AlegreStack review: PASS 3f9c2e1d4b5a69788c0d1e2f3a4b5c6d7e8f9a0b

Reviewer: one independent agent (another vendor), high effort. Lenses: thermo-nuclear, ponytail change mode (412 changed lines). no-comments: 6 comments removed.
Raised 14, held up 5, dropped 9 (already handled or not reachable).

Fixed:
- A deleted transaction stayed in the month total until relaunch (MonthTotals.swift:120); test added, seen red.
- Done when 3, "the badge hides at zero", was not met for a month with only refunds.

Left, on purpose:
- Rounding of currencies with three minor units is pre-existing; filed as its own ticket.

Rule added: control characters in names were also raised in PR 41; the code rules now cover every free string.
```

- One line per finding, in product words, with its location and how it was fixed.
- Name any reader that failed. A clean review says "no findings held up" and how many were raised.
- Never paste a reviewer's raw list.
- A new head needs a new record, by the rule in [SKILL.md](../SKILL.md#6-record-the-result), step 3.

## The hand-back line

The hand-back to Jorge carries one line per review, with the sha the diff was gathered at:

```
**Reviewed:** another vendor's model (acceptance, simplicity, failure cases) 6 raised, 2 fixed; edge cases (money) 3 raised, 1 fixed, 2 rejected (handled in the write). Meets the spec. Reviewed at a1b2c3d
```

A spec review's line goes on the spec: `**Spec review:** <reader>, <n> findings, <n> held up. Fixed: … For Jorge: … Noted: <tickets>.` When a reader missed a bug that later reached the main branch, the hand-back adds `escape: <reader>, <commit>, <why it missed>` and the ledger gets its line ([SKILL.md](../SKILL.md), "The ledger of misses").
