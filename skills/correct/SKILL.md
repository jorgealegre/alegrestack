---
name: correct
description: Find the mistakes that agents keep repeating in a repository and make each one impossible, by architecture, then types, then a lint, check or hook whose error names the fix, then a test, and a rule line last, each proven to fail on a real past mistake; use for "correct", and every time Jorge corrects an agent.
disable-model-invocation: true
---

# Correct

Jorge keeps correcting agents for the same mistakes. Change the repository so that the next agent cannot make them.

Assume that every contributor is an agent that sees only the files it opened, copies the nearest example, and takes the shortest path that compiles. Design the repository so that a change that looks right from one file is right for the whole repository.

A rule line that nothing enforces is the weakest fix. Agents skip it, and nothing fails. Reach for a rule line only when no structural fix works.

## Find the mistake classes

1. Read the recent commits, reverts, review comments and findings, tracker comments, agent instruction files (`AGENTS.md`, `CLAUDE.md`, rules, skills) and code comments that explain workarounds.
2. Read the existing rule table (below). For each rule, check whether its mistake happened again.
3. Group the mistakes into classes. A class counts once it has happened twice.

## Fix each class at the highest level that works

Try the levels in this order. Use a lower level only when every higher level does not work, and say why.

1. **Remove it with architecture.** Give each piece of state one owner and each task one supported way. Hide internals, so that the wrong import fails. Replace hand-synced lists with one source of truth. Delete old ways and dead code that an agent would copy.
2. **Enforce it with types,** so that the bad state cannot be written.
3. **Enforce it with a check whose error names the fix.** If bad code still compiles, add a lint, a CI check, a git pre-commit hook or an agent-host hook (for example a tool-call hook that blocks the wrong command). The error message names the file, type, function or command to use instead. If the pattern is already common, fail only when a change adds more.
4. **Test the behavior.** Fix or delete any test that still passes when the behavior it checks breaks, or that fails when only the internals change.
5. **Write a rule line last, only for a judgment call.** Nothing fails when an agent skips a rule line. Put it in the narrowest owner: the folder's `AGENTS.md`, the skill step where the mistake happens, or the project's `ALEGRESTACK.md`. A rule that applies to every project goes into the stack (`$ALEGRESTACK`), never into one project's files.

## Fix and prove

1. Fix the most frequent classes now, one commit each.
2. Prove that each new check fails on a real past mistake. Replay the original commit, diff or command against the check, and paste the failure. Then paste the passing run after the fix. A check that you never saw fail proves nothing.
3. Run the same command locally and in CI.
4. Put each exception on the offending line, or in the check's own allow list, with a reason, an expiry date and Jorge's approval. One entry per site, each with its reason.
5. For a stack skill or rule, change it in the stack repository and push it yourself, without asking. Ask first only for a standing requirement that Jorge has not asked for. Report each change in one line: what changed, why, the revision, and what future sessions will now do differently.

## Keep the rule table

Keep one table per owner, under the heading `## Enforced by`, in the owning `AGENTS.md`. The stack keeps its own table for rules that apply to every project. Each row pairs a rule with what enforces it.

| Rule | Check |
|---|---|
| One plain sentence: what to do or never do, and why. | The test, lint, hook or type that fails, by file and name, and its allow list with a reason per site. "None (judgment)" when the rule is a judgment call. |

- When Jorge corrects you, fix the mistake in the narrowest owner that prevents the same class of mistake, and add the rule to the table.
- If the rule is already in the table and nothing enforces it, the correction is a repeat. Fix it at the highest level that works, in the same change.
- When a check makes a rule's mistake impossible, delete the prose version of the rule from the instruction files. Keep only the table row (`$ALEGRESTACK/principles/encode-lessons-in-structure.md`).
- Drop a row once its mistake cannot happen at all, for example because the architecture removed it.

Run `reflect` (`$ALEGRESTACK/skills/reflect/SKILL.md`) at session close. It sends anything that a check could enforce here.

**Reply:** each class with its evidence, the level you picked, why a higher level did not work, and the proof that the new check fails on the real past mistake.

Adapted from PStack (Lauren Tan, MIT): skills/correct. See LICENSES/pstack.txt.
