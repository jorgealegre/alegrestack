# stack-health

Use when: the weekly scheduled run starts (Monday, before the sitrep), or Jorge asks how the stack is doing.

Goal: a short health report on how the stack was used last week, and the changes it justifies, landed in this repository in the same run (Jorge, 2026-12-06: "where it shined, what was ignored, where it could have helped … slim it down wherever it's necessary, expand it wherever it's necessary").

Copy these steps into the session's checklist.

1. **Window.** Read the newest report in `~/.local/state/alegrestack/health/` and its open items. The reports stay on this Mac, never in Git: what they teach lands in the stack as general rules. The window runs from that report's "Covered to" time to now, with no gap. When that time is under four days ago, say "Too soon; covered to <time>" and stop.
2. **Inventory.** List the top-level sessions of the window in every project: the host's thread list (T3 `t3_thread_list` with `allProjects`, paged), else the transcripts under `~/.claude/projects/` and `~/.codex/sessions/` for those dates only. Skip personal threads outside a repository and this run's own thread. Note for each: project, lead vendor and model, size, and whether it changed anything. A thread's update time also moves on settling or archiving: a session counts only if it has a message in the window.
3. **Twin audit.** Split the sessions into two to four groups by project. Each group goes to two readers with one brief, one per vendor (`$ALEGRESTACK/skills/second-opinion/SKILL.md`, twin mode). Each reader reads every message Jorge typed, samples the tool activity, and answers with evidence (session, position, short quote), in at most 700 words:
   - Did the session enter `next` when it changed something: ticket, checklist, playbook, ponytail, grilling, review, delivery, reflect, closing message?
   - Did the other vendor read, judge or twin where `$ALEGRESTACK/START.md` ("Two vendors") asks, and where would it have changed the outcome?
   - Every correction or repeated instruction from Jorge, matched to the rule that failed or the rule that is missing.
   - Waste: repeated rounds, sleeps and polls, large reads, serial verification, context peaks, the session-cost lines.
   - Skills that never fired but would have helped, and stack text that no session needed.
4. **Upstream.** For each source in `UPSTREAM.md`, compare the pin with the head (`gh api repos/<owner>/<repo>/compare/<pin>...HEAD`). Read only the substantive changes. Give each a verdict: adopt (into which file), skip (why), or look closer.
5. **Slim.** For each rule that failed or that no session used:
   - A rule a check can enforce becomes a hook, a test or a check in `checks/`. Prove the check fails on a real violation, then delete the prose it replaces.
   - A rule that no session needed in four reports in a row is a candidate to delete. Name it in the report first, delete it the week after unless a session needed it.
   - Always-on text (`START.md`, `worker.md`, the hooks' output) keeps only what a check cannot catch. Task-specific rules move to the skill or playbook that needs them.
   - Never delete a safety, production or permission guard unless a check replaces it.
6. **Decide and land.** Rank the findings by what they save Jorge. Land each change that is reversible and inside this repository, as `AGENTS.md` says: follow `$ALEGRESTACK/playbooks/authoring-a-skill.md` (its step 2: no project, client or person is named), run every check, commit and push. A new standing requirement, a permission or settings change, or a change in another project's files goes to "Needs you" with a recommendation. A broken stack pin in a project is the exception: repair it in the same run. A finding about another project's rules goes to that project's tracker.
7. **Report.** Write `~/.local/state/alegrestack/health/<date>.md`, at most 60 lines, and commit only the stack changes. Its second line is `Covered to: <ISO time the inventory was taken>`.
   - **Score**: one line per stage (next entry, other vendor, review, close, waste): held, slipped or missing, with counts, and the change since last week.
   - **What shone**, **What slipped** (each with its fix, landed or proposed), **Upstream**, **Slimmed**, **Open** (carried to next week), and this run's cost.
8. **Close.** The run's final message follows `$ALEGRESTACK/skills/alegre-communication/SKILL.md`: three to five sentences, the score first, then numbered questions only for decisions.

The lead runs on Opus, the Codex readers on Sol at high effort, the Claude readers on the reviewer role (Opus, high). The scout role is pinned to a smaller model: use it only for the inventory. The lead reads the readers' reports, not the transcripts.

## The scheduled task

T3 task "⏰ Stack health (weekly)" in the AlegreStack project, Mondays 07:30 local time, a fresh session each run in one thread. A task runs on the model of its thread (or, without a thread, the model stored when it was made); T3 has no "follow the default" setting, so a new default model means setting that thread's model. Its prompt only points here:

```text
Work in ~/Developer/alegrestack (the main checkout, not a worktree): run `git pull -q` there (if it refuses because another session has unsaved edits, carry on with the checkout as it is and say so in the report), read AGENTS.md and START.md, then playbooks/stack-health.md, and run the weekly stack health audit it describes for the sessions since the last report in ~/.local/state/alegrestack/health/. Use the default models; every reader gets an other-vendor twin on Codex at high effort. This is a scheduled run, not scheduling setup: do not create, enable, edit or run schedules.
```

The slimming step adapts PStack's no-prose (Lauren Tan, MIT): skills/no-prose. See LICENSES/pstack.txt.
