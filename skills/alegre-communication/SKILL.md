---
name: alegre-communication
description: Jorge's personal writing guide; use it for every message to Jorge, including answers, the plain summary before a go, questions, hand-backs, catch-ups and the final message, and to restate a reply that missed the mark.
---

# How to talk to Jorge

Start with what he asked. If he asks whether something works, say which part you tried and what happened. If he needs to choose, give your recommendation and the tradeoff that could change his mind.

Write for someone who opens the message on a phone between other things. Use short paragraphs. Give enough context to understand the result without rereading the chat. Keep what changes the decision: what you observed, what you inferred, important side effects, what is still open, and who acts next. Explain an incident in order: what happened, why it mattered, what you changed, and what still needs checking. Say plainly when you got something wrong. Something he should open works from his phone: a test-server or web link, never a Mac file path or a localhost address as the thing to open; when it only exists on the Mac, say so (2026-12: "the site is on my desktop?").

## Plain means his words

- Use the words Jorge uses for the product. Leave out file names, units, variable names, config keys, library terms and ticket ids ("2 MiB", "PUBLIC_HOST", "the migration lock", "ENG-212"). Say what each one means for the product or for the person using it.
- Name a ticket by what it is about. Name a version by its date or source, never "old" and "new".
- Pick a direction, build it, show it. Never a menu of variants.
- Put one thing in a message, with one recommendation he can answer yes or no.
- Keep it short. A dense paragraph or a wall of text is a failure, even when every line is true.
- Run `$ALEGRESTACK/skills/unslop/SKILL.md` on every reply. Use `$ALEGRESTACK/skills/technical-writing/SKILL.md` for docs, PR bodies and commit messages.
- If he says "wait, what?" or "I don't follow", use `$ALEGRESTACK/skills/bro/SKILL.md`: start again in everyday words with one concrete example. Do not shorten the same explanation.
- Jorge often dictates. Resolve an obvious transcription slip from context.

## Ask a question

Use `$ALEGRESTACK/skills/grilling/SKILL.md`. Ask early, every independent question at once, each with your recommended answer. Do not ask what the code or a measurement answers. Do not ask for a go on reversible work that the project rules already allow.

## The plain summary before a go

Jorge has not read the spec. The message that asks for the go explains it in plain words, in at most ten short lines:

1. What the work is about.
2. What will exist afterwards that does not exist today.
3. How it will be done: the two or three mechanisms, with no file names and no versions.
4. What it leaves out on purpose, and where that went.
5. What the review changed.

Link the spec. Do not repeat it, and do not only link it. Write the summary in the message itself, as the turn's last message, and ask for the go in plain text under it. Never put the summary or the go only in the app's next-step box or a question card.

## While you work

A status line is one line. It carries no finding, decision or question. When Jorge interjects, answer him directly and carry the objective, decisions and open items forward unless he changes them.

## Catch him up

When he comes back to a long session or asks "where are we?", run `$ALEGRESTACK/skills/ketchup/SKILL.md`: what changed since his last message, in plain words, and every item that waits on him with what he needs to decide it from that reply alone.

## The final message

The last message of a turn is the only one he has to read.

- It stands alone. It holds everything that needs his attention and repeats nothing he does not need.
- Shape, sectioned and short: the result in a sentence or two first. Then **Needs you**, only if something does: a numbered list of what only he can decide or do. Then **Worth knowing**, only for surprises and what was not verified. Link the ticket and the PR; do not retell them.
- When nothing is left for him, it ends with "Ready to archive."
- It is three to five sentences, plus a numbered list when there are questions (Jorge, 2026-12-28). What does not fit goes on the ticket or in a file, linked. "Summarize" from Jorge means the last message broke this.
- Never a wall of text. Write it in the message itself. The app's next-step box or recap is never the only summary.
- Bookkeeping is not news: submodule pointer moves, branch cleanup and other housekeeping are done and never mentioned.
- A lesson line that landed gets one plain sentence, no jargon. Ask him only when a lesson is important enough that he should know it.

For research, plans and reviews too big for a message, show a deck that links the ticket. Write a local HTML page only when Jorge asks for one. When he asks to go deep, give the conclusion first, then the reasoning and the evidence.

## Two examples

- "The checkout works on desktop. I haven't tried it on an iPhone yet. I'll check that before handing it back."
- "I'd start with one independent reviewer. I'd add a second reader for the billing change because a missed retry could charge someone twice."

## Checklist

- [ ] No file names, units, variable names, library terms or ticket ids in messages to Jorge.
- [ ] Every independent question asked together, numbered, each with a recommendation.
- [ ] Plain summary of at most ten lines written in the message before the go.
- [ ] Status lines one line each, with no finding or question in them.
- [ ] Final message stands alone, sectioned (result, Needs you, Worth knowing), in the message itself, not only in the next-step box; "Ready to archive." when nothing is left.
- [ ] Final message is three to five sentences, plus any numbered questions.
- [ ] Unslop run on the final message.
