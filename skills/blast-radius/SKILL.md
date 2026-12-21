---
name: blast-radius
description: Find what a change could break outside its diff before it ships, and prove the one fact it is safe because of by running real code; use for "blast radius of X", "what could this break", any change that touches callers, contracts or stored data, or a small diff you do not trust.
disable-model-invocation: true
---

# Blast radius

Find what a change breaks somewhere else, before it ships.

This skill is a companion to `how` and `why`. `how` tells you what the code does. `why` tells you why the code has its shape. Blast radius tells you what the change breaks somewhere else.

Listing the callers is not the job. An agent can grep the callers in a second. The job is the breakage that grep does not show you.

## Do not trust your own writeup

A blast-radius writeup that sounds right is worthless. It reads as convincing whether or not it is true. So do not hand back only the writeup. Find the one or two facts that the whole writeup depends on, and prove them by running code.

### How sure are you

For each fact that the change's safety depends on, take it as far down this list as is cheap. Say where it stopped.

1. You said so. This is worthless on its own.
2. You pointed at the line: a real `file:line`, or the library's own source.
3. You showed that the bad case cannot happen. You walked the failure step by step, and it does not reach.
4. You ran it. A script or test calls the real code and fails loudly if you are wrong.
5. You reproduced it in the running app.

Step 4 is usually one small script. The script imports the same library that the app ships and calls the exact function that you are worried about.

## Steps

1. **Read the change.** Read the diff, the symbols that it adds, changes and deletes, and what it now does differently, including the part that the diff does not spell out. Pull the PR and its commits (`gh pr view`, `gh pr diff`).
2. **Find the one fact that the change is safe because of.** Most changes that look risky are safe because of a single fact, such as "this call only drops cache entries that are already dead, and does nothing else". Find that fact. If it holds, most risky cases clear at once. Spend your time here, not on a long list of maybes.
3. **Look where grep stops.**
   - Read the source of the library that you call. Check its pinned version and any local patch.
   - Work out when things run: microtasks, unmount and teardown, the framework's update cycle (Solid versus React, SwiftUI view updates, Compose recomposition).
   - Follow what a symbol search misses: the JSON that an API returns, a database column, a wire format, another language or another app reading the same bytes, a contract shared between repositories (a schema, a golden file), a feature flag, and code three hops downstream.
   - Follow unchanged consumers: background jobs, sync, older saved data, and other screens that share the query or the component.
   - When a change widens the set of records that a screen or job reads, walk one record that was excluded before through the unchanged readers, sort keys and actions.
4. **Be honest about each risk.** Give each risk a real chance of happening and a real cost if it does. Keep the risks that you confirmed. List the risks that you checked and cleared separately. Cite a real `file:line`. A search that finds nothing is still an answer. Never make up a caller or an API.
5. **Prove the one fact.** Write a script or test that runs the real code. Run it, and paste what happened.
6. **For a big or wide change, run it as an arena** (`$ALEGRESTACK/skills/arena/SKILL.md`). Ask more than one model the same question and merge the answers. Different models catch different real bugs.

## What to hand back

- **What it does.** What changed, including the part that is not obvious.
- **The one fact that it is safe because of.** State the fact, say which step of the ladder you got it to, and show the proof. If you could not prove it, write "unproven".
- **Risks.** For each risk: how it breaks, the `file:line`, how likely and how bad, and how to check. Paste the proof for the risks that matter.
- **Cleared.** What you checked, and why it is fine.
- **Before you merge.** The cheapest test or reproduction that catches the real bug, including the script that you wrote.

Write the reply through `unslop` (`$ALEGRESTACK/skills/unslop/SKILL.md`). Cite real code. Strip anything private before the text goes anywhere public.

**Reply:** the writeup above, with the one safety fact either proven or marked unproven.

Adapted from PStack (Lauren Tan, MIT): skills/blast-radius. See LICENSES/pstack.txt.
