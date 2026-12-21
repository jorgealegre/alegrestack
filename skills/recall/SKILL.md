---
name: recall
description: Rebuild recent working context from past session transcripts, live repository state and the shared record (tracker, PRs, error reports), then hand back a short current-state brief; use for "recall my work on X", "catch me up", "where did I leave off", or before starting or resuming work.
disable-model-invocation: true
---

# Recall

Before you start or resume work, rebuild the recent working context and hand back a short brief: where things stand now, and what to do next.

Keep it tight and on topic. Read only what the in-scope threads need, then stop.

The context lives in two records:

- **The session transcripts** hold what agents did and decided.
- **The shared record** holds what happened around the same code under other names: the symptoms users keep reporting, the fixes that shipped and got reverted, the errors still firing in production. It lives in git, the PRs, the project's tracker, linked documents and chat threads, and the error tracker. The project's `ALEGRESTACK.md` names each one. A feature with a long bug tail keeps most of its story there, so do not rebuild it from the transcripts alone.

Where the transcripts live:

- Claude Code: `~/.claude/projects/<slug>/<session-id>.jsonl`. The `<slug>` is the absolute workspace path with each `/` turned into `-`, so `/Users/you/proj` becomes `-Users-you-proj`. A worktree has its own slug. Each line is one message.
- Codex: `~/.codex/sessions/<yyyy>/<mm>/<dd>/*.jsonl`. A date folder holds every project's sessions: read only the first line of each file (its `cwd`) and open only the ones whose `cwd` is this workspace.

## Steps

1. **Classify, then route.** To resume one specific earlier session, use the "Resuming another session's work" section of `$ALEGRESTACK/skills/ketchup/SKILL.md`, not this skill. A human-readable summary of the work for someone else is a different task. Recall loads working context across recent sessions before you act. If Jorge already gave a full state capsule (paths, branch, the change), use it and skip the mining.
2. **Lock the scope before you search.** Pin the window ("recent" is a real range; the default is the last 7 days), the topic if one is named, and the workspace (the default is the active one and its worktrees). Never read another project's transcripts unless Jorge asks. State the scope back. Never quietly turn "all" into "the recent N".
3. **Fan out across the transcripts.** Start parallel `alegre-scout` subagents, each with one slice of the transcripts. Tell every subagent:
   - Order candidates by real modification time (`ls -t`), never by file name.
   - Grep for the topic first. Then read only the matching sessions, and only their relevant parts.
   - Skip the current session and obvious noise (subagent, evaluation and test sessions).
   - Return one block for each session, in the same shape: topic, the goal, decisions, open threads, struggles and corrections, and artifacts (PRs, tracker items, branches). Each block cites the session id.

   For one or two sessions, skip the fan-out and search directly. The raw transcripts stay in the subagents. The lead gets only their findings.
4. **Sweep the shared record** whenever the topic names a feature, file, subsystem, area or bug. This is the default, not a judgment call, and "my work on X" does not exempt it. Start one investigator subagent for each source, with a subagent type that can use the project's connectors (the tracker, the error tracker). Ask each one: "What is the current state, what was tried and did not hold, and what are users still reporting?" Run them in parallel with the transcript mining. An empty result is a finding. If a connector is unavailable, skip it and say so. Fold what comes back into the brief. Skip this step only for pure activity recall with no named target ("what did I do this week"), where the transcripts and live state are the whole answer.
5. **Verify against live state.** Check the PRs, branches and tracker items that the mining and the sweep surfaced with `git`, `gh` and the tracker. Inspect the working tree, the remote heads, the open PRs and the current CI. Check whether each older conclusion still holds before you repeat it. When the answer depends on what an agent actually did (the tools it ran, the files it read, the errors it hit), read the full transcript, not a trimmed copy.
6. **Write the brief** to the contract below. Group it by thread. Stay on the named topic.

## Output contract

Lead with the capsule, then the threads, then the problems, then the next move. Put deeper detail below, or cut it.

- **Capsule.** At most 5 bullets. What this work is, and where it stands overall.
- **Threads.** One line each, with exactly one status tag in front: `[merged #N]`, `[open PR #N]`, `[in flight <branch>]`, `[verified, uncommitted]`, `[reverted #N]` or `[planned, not started]`. A thread without a tag is not done yet, so tag it.
- **Problems.** At most 5, the recurring ones. Include the symptoms users keep reporting and any fix that shipped and was reverted, so the next attempt starts where the last one failed.
- **Next move.** The single most useful next action, stated concretely.

An adjacent feature or tracker item stays out unless it blocks this one. When the capsule and the thread lines outgrow a screen, cut detail before you cut threads. Write the brief through `$ALEGRESTACK/skills/unslop/SKILL.md`. Cite transcript findings by session id, and shared-record findings by their source (PR number, tracker item, chat link, error-tracker issue). Remove private context before any public output.

**Reply:** the brief, to the contract above.

Adapted from PStack (Lauren Tan, MIT): skills/recall. See LICENSES/pstack.txt.
