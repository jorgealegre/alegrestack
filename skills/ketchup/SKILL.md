---
name: ketchup
description: Catch the user up when they return to a long session ("where are we?"), with what waits on them first, then a short story in plain words and small visuals, then every action item with what they need to decide it from the reply alone; also the pickup steps for an agent resuming another session's work; use for "ketchup", "where are we", "catch me up", or when resuming a session.
disable-model-invocation: true
---

# Ketchup

Catch the user up on what changed in this chat since the last message they wrote before asking. Help them understand each change, not only where it stands. Then lay out every call that waits on them, so that they can make it from your reply alone.

Notifications and subagent results are not the user's messages. Assume that the user remembers their last message and nothing after it.

Use the voice of **bro** (`$ALEGRESTACK/skills/bro/SKILL.md`) and of `alegre-communication`, not their task: plain words, short sentences, no jargon, like one person catching up another. Say what changed for the user, not how you did it. Say "the tests pass", not "CI is green". Leave out hashes, file paths, commands, build numbers and test counts unless the user needs one to act. Call each PR, ticket, branch or agent by what it is, in words the user would know ("the month swipe fix"), not by an id or a label that you invented. Put the id in its link. If a fact needs context to make sense, give the context or leave the fact out.

## Gather what changed

Keep this turn read-only. Make visuals only from what you already have. Do not change code, start an app or a job, or post anything.

1. Collect your own work since that message, the reports from subagents, and messages from anyone else in this chat.
2. Check the current state of each PR, CI run, ticket or agent that this chat touched (`gh pr view`, `gh pr checks`, the tracker). Do not report a state from memory.
3. Check each number that you will show against the facts it comes from. Say so when you correct one.

An action item is a call or a step that only the user can take: a product choice, an approval, an irreversible action, or access that you lack. Include any action item still waiting on the user, even one raised before their last message. Work that you can still do yourself is not an action item. Never make up a call to fill the reply. A step that the user did not ask for and the work does not need is not an action item, unless it is irreversible and waiting on the user. Give that step one line and no visual.

One call can cover many items, such as each PR in a set that waits for a merge. For each item, collect its link, what it changes for users, the evidence behind your pick, its risk, and your pick. Write "unknown" for a fact that the call needs and you do not know. Leave out a link that you do not have.

## Write the reply

Spend words on the calls, not on the story. Keep what happened under 100 words, not counting pictures, and shorter when less happened. Leave out work that changed nothing for the user. Give each action item about 30 words. The reply grows with the number of items: two items need well under 150 words in all, not counting pictures; thirty items need far more. Never cut items or shrink them to stay under a word count: no count in place of a list, and no link in place of an item. A link can add depth, but the reply alone must be enough to decide.

### 1. What waits on the user

Open with one short sentence that names what waits on the user, or says that nothing does. The action items give the detail. If nothing happened and nothing waits on the user, say so and stop.

### 2. What happened

Show what happened, pictures first.

1. Embed the screenshots and videos that the work produced, then any diagram that explains a change.
2. Sum up in one short bullet per thing the user asked for: what came of it, and whether it is done, still running, failed, or not checked. Write each line the way you would say it out loud: "Search was slow from a missing index", not "Search review: done" or "Slow search: missing index". Name any bug that you found and fixed on the way. Each line must stay true when read alone. Never mark something done that still waits on the user. Leave out anything that the action items say.
3. Under the summary, under **Worth knowing**, give at most three short lines that change what the user knows or must do: surprises, and what was not verified.
4. Name in one line any work left that you can do yourself.

### 3. Action items

List the action items under **Needs you**, numbered. Ask the call that the user owns, such as merge, approve or pick, and give your pick. A step that you would take first goes in your pick. So does anything that must happen first, and anything that cannot be undone. Link each PR, ticket or agent that a call is about, also in a call between options.

Fit the shape to the call:

- **A call about one item** is one bullet: the call, your pick, what it changes for users, the evidence behind your pick, and its risk, with the item named once.
- **Items that share a call:** write the call and your pick once. Then give each item its own bullet, riskiest first: its link and name, what it changes for users, the evidence behind your pick, and its risk. Name an item's pick only where it differs from the call's.
- Give each item's risk even when it is low, such as "Low risk: only the colors change."
- Say what waiting costs only when it is more than a delay, such as a deadline or lost data.
- **A call between options:** give every option that the work weighed, each with what it gets the user and what it costs, and the current state when there is one. Those costs are the call's risk, so add no separate risk line. When the screenshots above show the options, write each option's gain and cost under its screenshot.

## Visuals

A visual is a picture: a screenshot, a video, a Mermaid diagram, a chart or diagram from the host's inline visual tool, or a generated image. A Markdown table is not a visual, even with before and after columns.

When something is easier to grasp as a picture than as sentences, draw it: how a design or system works, a PR stack or dependency chain with each PR's state, a before and after of a fix, or options side by side. Never draw a status list, a list of action items, or boxes with nothing connecting them. Never give a fact twice, in text or across visuals.

Keep each visual small enough to read at a glance: at most six boxes, with at most eight words in each. Write labels as plain words that a person would say, not tags like "Tests: pass". A fact that needs a sentence belongs in the text, or nowhere.

Embed screenshots and videos inline when the change is visible, not only as links. If a visible change has none, mark its summary line "No screenshot yet", and say there what changed on screen. Draw diagrams and charts from facts that you have: a Mermaid diagram for how things connect, and a chart for numbers. Never invent a number. Never draw or generate a picture of a screen that you did not capture. Link only artifacts that exist.

## Resuming another session's work

Use this section when you are an agent that picks up work another session started: a handoff, a crashed or compacted session, or "continue where X left off". You own the resume point. Read the prior trail. Do not redo it.

1. **Find the prior trail.** Use the ticket in the project's tracker (its spec, comments and handoff), the pushed branch and its PR, and the prior session's transcript. Each program keeps its transcripts where `$ALEGRESTACK/skills/recall/SKILL.md` ("Where the transcripts live") says. Read only the current workspace's transcripts. Never search across other workspaces' folders: that reads private chats from unrelated projects. Read the overview and the last messages first, then scan back for the decision points. Parse a long transcript in a subagent and keep only the reduced timeline in the main session (`$ALEGRESTACK/principles/guard-the-context-window.md`). Start it as an `alegre-scout` (`$ALEGRESTACK/START.md`, Subagents).
2. **Rebuild the operational state.** Find the branch and worktree, the dirty files, what already landed (`git log` and `git diff` against the base), the remote heads, the open PRs and their CI, the open tasks, and the decisions made. Recheck first anything the trail says was waiting. The prior trail is authoritative input. Resist the urge to derive it again.
3. **Compare done with pending.** Compare what shipped against what was planned, and name the resume point. Do not rerun the prior reproduction or redo completed work. A "let me verify from scratch" pass treats the trail as untrustworthy when it is authoritative.
4. **Route the remaining work** to the matching playbook in `$ALEGRESTACK/playbooks/` or to `next`, and pick the verdict: continue the execution, ship a finished recommendation, confirm or override a prior conclusion, or write a postmortem of a failed run. The pickup ends here. The routed playbook owns the rest.
5. **Verify the inherited claims** against the original goal, on the real artifact (`$ALEGRESTACK/principles/prove-it-works.md`). A passing prior self-report is not the proof.

**Reply (pickup):** where the prior agent stopped, what you inherited and what you redid (ideally nothing), the resume point, and the outcome.

For a recap across several sessions or a time window, use **recall** (`$ALEGRESTACK/skills/recall/SKILL.md`).

Adapted from PStack (Lauren Tan, MIT): skills/ketchup and skills/poteto-mode/playbooks/session-pickup.md. See LICENSES/pstack.txt.
