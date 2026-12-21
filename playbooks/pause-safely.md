# pause-safely

Use when: the person explicitly asks you to pause or stop. On "keep going", "going to bed, keep going", or "don't stop", do not pause.

You own a clean stop. Leave a checkpoint a cold-start agent can resume from. A pause leaves unfinished changes recoverable and distinguishes verified results from pending checks. Copy these steps into your task list.

1. Stop at a safe boundary. Finish the current atomic step or back out of it. Start nothing new, and cancel any nested subagents.
2. Take no irreversible action to pause. Open no PR and push nothing, unless you already had a PR out.
3. Make the work durable. Commit uncommitted edits as one clear `wip:` commit on the current branch so nothing is lost. If the tree is broken, say so in the commit body in one line.
4. Write the resume note off-context, in a place that outlives the session (a comment on the ticket, or a file outside the tree). Capture the intent, what you were doing, the progress and what is verified, the current state, the next steps, the key files, and the gotchas. Record exactly what was waiting, so a resumed session can recheck that condition first. If a `$ALEGRESTACK/skills/show-me-your-work/SKILL.md` trail exists, point at it instead of duplicating it.
5. Release temporary workers, fixtures, and deploy slots after you have preserved their evidence.

**Reply:** where you are in the loop, what is on disk versus still in your head (paths, no diff dumps), the commits you made and whether the tree is clean, and the first action on resume. This is a pause, not a final report.

Adapted from PStack (Lauren Tan, MIT): skills/poteto-mode/playbooks/pause-safely.md. See LICENSES/pstack.txt.
