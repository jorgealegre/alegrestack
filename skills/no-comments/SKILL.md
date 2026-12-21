---
name: no-comments
description: Remove comments with a helper that did not write them, then act on what the comments reveal; run on every code change before review, and as a report-only sweep when Jorge asks for a comment audit.
disable-model-invocation: true
---

# No comments

An author defends their own comments. So a helper with a clean context judges them, deletion is the default, and a comment that explains our own code is a sign that the code must change. Comment Sicko is that helper. Its brief is `$ALEGRESTACK/skills/no-comments/comment-sicko.md`.

## The comment rule

This rule applies in every project and wins over any project rule about comments. Only the keep list below lets a comment stay.

- No comment that narrates the code.
- No comment that justifies a detour or a hack. Fix the hack. If it must stay for now, record it as a tracker item.
- No comment that restates what the code says: restated names, banners, commented-out code, changelog notes.
- A business rule or a decision found in a comment moves to the tracker (a ticket or a document), and the comment goes. The tracker is the one the project's `ALEGRESTACK.md` names.
- A stated constraint ("do not remove", "keep this order") becomes a type, a test or a lint rule where possible. Then the comment goes.
- No ticket ids in comments. A keep comment links an outside issue or standard, never our own tracker.
- `// MARK:` lines stay, because tools read them, like lint and formatter directives and license headers. Other region banners count as narration.
- The author leaves comments outside the change alone, except a comment that names a symbol the change renamed. The others wait for a sweep.

The keep list is in the helper's brief. It has five items. Nothing else stays.

## When it runs

- **Change mode.** On every code change, after the build and before review. Skip it only for a change with no code (configuration, docs, rules).
- **Sweep mode.** When Jorge asks for a comment sweep or a codebase audit. The helpers report only and never edit. The lead then fixes what they found, in the same session ("Sweep mode follow-through").

## Run it as its own helper

Start Comment Sicko as a subagent with a clean context. Never judge comments in the session that wrote them. The work is mechanical, so start the helper as an `alegre-scout` (`$ALEGRESTACK/START.md`, Subagents). Give it these items and nothing more:

- The path to `comment-sicko.md`.
- The mode (change or sweep).
- The scope.
- The path to the project's `ALEGRESTACK.md` and to the nearest `AGENTS.md`.

Do not restate its rules in the brief. While the helper runs in change mode, the lead does not edit the same worktree.

## Scope

- **Change mode.** Use the files or diff that the caller names. Otherwise use `git diff $(git merge-base <base> HEAD)`, which holds the committed and the uncommitted work since the base. The default base is `main`. The scope is every comment added or touched by the change, plus existing comments on lines the change touched. Comments outside the change wait for a sweep.
- **Sweep mode.** The lead splits the codebase into units: one unit per repository. A repository with more than about 150 source files is split by module or package. Start one helper for each unit, all in one message, so they run in parallel. Each helper lists every comment with `git grep -nE` for the unit's comment forms (`//`, `/* */`, `///`, `/** */`, `#`). It skips generated and vendored code.

## Steps

1. Start the helper with the scope, as above.
2. Audit its report and its diff. Reject these:
   - an edit to application code (anything that is not a comment);
   - an edit outside the scope;
   - a deletion of a comment that a keep-list exception protects;
   - a `MUST KILL` flag with a wrong reason;
   - a flag that treats deliberate, kept code as guilty.

   A reshape flag on a surprise in our own code stays actionable. Do not restore that comment. A keep survives only with proof that it is about something we cannot change. Check for scoped lint and TypeScript suppressions that the helper missed. A suppression of a rule that protects correctness or safety stays an actionable `MUST KILL`. Restore a deletion only with the exact exception and proof inside the scope. Before you accept a thin `IMPORTANT` or `do not remove` kill or keep, trace its symbol or run `$ALEGRESTACK/skills/why/SKILL.md` on it. If a kill stays unclear, do not restore the comment. If a keep is refuted or stays unclear, delete the comment. If a report fails the audit, revert its edits and rerun it once with the failure named. If the second report fails, reject it, report it as open, and fail the no-comments step.
3. Fix the trivial accepted flags directly: delete a dead path, drop a parameter, or use the real API. If any fix needs a new shape, run `$ALEGRESTACK/skills/architect/SKILL.md` once for the whole accepted set and the code around it. Stop at the sketch. The architect step shapes the fix. Step 4 builds it.
4. Build the smallest root-cause fix inside the scope. Remove every workaround the flags name. If the root cause is outside the scope, land the smallest fix inside the scope and report the rest as open. `$ALEGRESTACK/principles/fix-root-causes.md` and `$ALEGRESTACK/principles/redesign-from-first-principles.md` guide the intent only. Neither one allows you to widen the scope or to fix instances outside it. Never add a guard that hides a symptom.
5. Handle the constraint comments. These say "do not remove", "do not change wording", "keep this order" or "talk to X before changing". Keep the ones about things we cannot change. For the others, choose the cheapest type, runtime check, test or CI lint inside the scope that enforces the claim. The comment rule above is standing approval, so encode it, then delete the comment. If no cheap encoding fits inside the scope, delete the comment, file a tracker item for the constraint, and report it as open.
6. Move every business rule and decision that a comment held to the tracker. Search the tracker first. If the rule already lives there, link it and do not duplicate it. Then delete the comment.
7. Report the result.

## Sweep mode follow-through

A sweep is worth its cost only when its findings get fixed (Jorge, 2026-12-05: "I want the session to actually be useful, not only get rid of the comments and create tickets, but also fix and address the things that you find"). The helpers edit nothing. The lead checks each finding against the code, then:

1. Asks Jorge, once and up front, every question the findings raise that only a product owner can answer (`$ALEGRESTACK/skills/grilling/SKILL.md`), each with a recommendation.
2. Deletes the comments, and fixes every `MUST KILL`, encoding and hack the findings name, in the same session, through the steps above and the project's normal review and delivery. One PR per repository and area keeps each review readable.
3. Writes a business rule or decision that a comment held to the tracker only when the tracker does not hold it yet, then deletes the comment.
4. Files a tracker item only for a finding that cannot land in this session: it waits on Jorge's decision, needs production, or sits in code that another session or a pause owns. The close lists each one.

## Report

Give these counts and lists: comments deleted, comments restored, reruns, the architect sketch if any, fixes made, constraints encoded, constraints left open with their tracker items, rules moved to the tracker with their links, and other open work. The PR body states the counts and links the items.

Adapted from PStack (Lauren Tan, MIT): skills/no-comments and agents/comment-sicko, with Jorge's comment rule and a sweep mode added. See LICENSES/pstack.txt.
