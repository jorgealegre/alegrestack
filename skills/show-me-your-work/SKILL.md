---
name: show-me-your-work
description: Keep a reviewable decision trail for long or unattended work as a TSV log with one row per decision (what, why, evidence, result), audit it against the transcript, and have a reader from another vendor scan it before hand-back; use for autonomous or multi-phase runs, or work Jorge reviews after stepping away.
disable-model-invocation: true
---

# Show me your work

Keep one canonical log.

## The format

A single TSV file, one row for each decision. Cells stay on one line. Evidence is a pointer, not prose.

Copy `references/decision-log-template.tsv` (the header row) to start a clean log. The columns:

- **ts.** An ISO 8601 timestamp.
- **phase.** The phase or workstream.
- **decision.** What was chosen or done, in one line.
- **why.** The reason, in plain words. If a principle drove it, say the reason plainly, not as a jargon tag.
- **evidence.** A link or path that proves it: a commit hash, a PR number, `file:line`, or an artifact, trace or screenshot path. Never a paragraph.
- **result.** The outcome or the state of the done predicate: `tests green`, `reverted`, `pixel-diff 0`, `INCONCLUSIVE`, `open`.

An example, plain-spoken so that a reviewer reads it at a glance:

```
ts	phase	decision	why	evidence	result
2026-05-24T09:02:00Z	frame	counted the work first, about 100 components and roughly 75 hours	wanted to know the size before starting a long run	commit 3a9f1c2	found 5 things to sort out before starting
2026-05-24T09:40:00Z	harness	took screenshots of the old version before changing anything	so we can compare old against new and catch any visual change	scripts/snapshot.sh, baseline/	saved 120 reference screenshots
2026-05-24T11:15:00Z	widget	moved the widget styles over without changing how it looks	keep the change small and the result identical	commit 7c21e0a, pixel-diff 0	looks identical, tests pass
2026-05-24T12:30:00Z	widget	threw out a helper's work because its screenshots were blank	checked the real files instead of trusting its summary	worktree reset	reverted, tightened the instructions for next time
```

## Logging a row

Write each entry the way you would tell a teammate what you did: plain words, concrete actions, no AI phrasing and no abstract jargon. `$ALEGRESTACK/skills/unslop/SKILL.md` applies to log text too.

Use the helper: `scripts/log.sh <logfile> <phase> <decision> <why> <evidence> <result>`. It stamps `ts`, writes the header on first use, strips stray tabs and newlines, and puts a single quote in front of any cell that starts with `=`, `+`, `-` or `@`. A plain `printf` that appends a row works too, but guard those same characters when cells come from generated or user-supplied text.

Log decision points and checkpoints, not every action: a fork chosen, a unit completed with its verification result, a pivot or revert with its trigger, a blocker found, a gate fixed. For loop runs, log one row for each iteration. Skip the trivial and the self-evident.

A run is one agent conversation, including its later turns and any summary of it. A pickup, a replacement agent or a new chat starts a new run. When a run adds to a log that already has rows, its first row has the phase `start`. So does its first row after another run's `start` row. So a run that comes back to a log in a later turn first reads the last rows of the log, to see whether another run wrote since. A `start` row names the `ts` range of the earlier rows that this run did not write, and its evidence names this run, such as its session id. Use the phase `start` for nothing else.

## Where it lives

By default the log is a working file, not a committed one. Keep it at `decisions.tsv` in the work folder, or at `.audit/<task-slug>.tsv` when several efforts run at once, and keep it out of git.

Commit it only when the work is ambitious enough that a reviewer needs the trail to trust the result. When the project's `ALEGRESTACK.md` names the tracker as the record of decisions, also post the rows that changed direction to the ticket, or attach the log.

## Rules

- Append only. A wrong call gets a new row that replaces it. Never edit or delete history.
- Prefer evidence that committed scripts produce over one-off checks made by hand (`$ALEGRESTACK/principles/encode-lessons-in-structure.md`).

## Audit the log against the transcript

At the end of the run, before you hand back, check that the log told the truth. Read this run's transcript. `$ALEGRESTACK/skills/recall/SKILL.md` ("Where the transcripts live") says where each program keeps it. Do not glob across other projects' transcript folders, because that reads unrelated private chats. Walk this run's rows against what actually happened. Each stretch of this run's rows begins at one of this run's `start` rows, or at the first row if this run created the log, and ends at the next `start` row of another run.

- Check that every row maps to a real decision or action.
- Check that each row's evidence resolves and shows what the row claims.
- A fork, pivot or abandoned approach that shaped the work but is not logged is a gap. Add it.

Correct the log, not the story. The audit never edits or removes a row, even an invented one. When a row records neither a real decision nor a real action, or its claim or evidence is wrong, add a row that replaces it with what actually happened and a pointer that resolves. The audit does not check rows outside this run's stretches. If this run's own work shows that one of them is wrong, replace it like any wrong call.

## Review of the trail by another vendor

Before you hand back, have a reader on a model from another vendor read the trail. Use `$ALEGRESTACK/skills/second-opinion/SKILL.md`. When no other vendor is available, start a fresh subagent with no part in the work, and say that the review was not cross-vendor. Self-review is not a substitute. The reader gets the audit trail and the run's transcript, and flags what Jorge should pay attention to. It does not redo the work. It scans for what is weak or risky:

- decisions logged with weak or missing evidence;
- verification steps that were skipped, or claimed without proof in the transcript;
- choices that look risky in hindsight (premature, scope creep, a symptom papered over);
- gaps that Jorge would miss on a quick read.

Every reply for a run that produced a trail ends with an **Attention** section. Its first line names the reader: `reviewed by <reader>`. Then list each flag, with the rows or moments it points to. "No flags" is a valid value. The reader's name is not optional. When the project's closing message has a fixed shape, put the Attention items in its part for what Jorge should know.

## Reading the trail

Read it top to bottom, follow the evidence pointers, and spot-check. GitHub renders a committed TSV as a table. In a terminal, `column -s$'\t' -t decisions.tsv` renders it.

## Using this from other skills

Other skills send their audit trail here instead of inventing one. They name this skill and let it own the format. They do not restate the columns.

Adapted from PStack (Lauren Tan, MIT): skills/show-me-your-work. See LICENSES/pstack.txt.
