---
name: grilling
description: Interview Jorge about a plan, decision or idea until nothing that changes the work is assumed, every independent question on the frontier at once, each with a recommended answer; use when shaping a spec, when a plan needs stress-testing, or when Jorge says "grill".
disable-model-invocation: true
---

# Grilling

Interview Jorge until you both share one understanding of the plan. Ask until nothing that would change the work is left assumed. Then stop.

## Map the design tree

Model the subject as a **design tree**: every decision branches into the decisions that hang off it. The **frontier** is every decision whose prerequisites are already settled. Those are the only questions you can ask now without guessing at answers you have not heard.

The root is the premise. Attack it before anything hangs off it. Is the problem real today, as seen in the code, the data or Jorge's own words, and not only in the ticket? Would a default or a deletion do instead of a build? If the premise does not hold, the grilling ends: rewrite or close the ticket, and say why.

Every number in the tree says where it came from: measured, inferred or a guess. If the plan rests on a guess, measure it before the plan is written.

Keep the tree in your working notes, not in the message to Jorge. After each answer, update the tree: a settled decision pushes the frontier outward and unblocks the questions that depended on it. Recompute the frontier from scratch every time.

## Ask the whole frontier at once

There is no limit on how many questions one message carries (Jorge, 2026-11-27). Ask every frontier question that does not depend on another unanswered one. A question whose answer depends on another waits for that answer.

1. Order the frontier questions by how much work each answer changes, the biggest first, and number them so Jorge can answer by number.
2. Ask each in plain, everyday words. Say what the choice is about in terms of what a person will see or do, not in terms of code. Never use a ticket id. Name the thing instead.
3. Give your recommended answer and the one tradeoff that could change his mind.
4. Word the question so that "yes" accepts your recommendation. Check this before you send it. If your recommendation argues against the question as worded, reword the question.
5. Wait for his answers. Write each on the ticket with the date. Then update the tree and ask the new frontier. A question he skipped stays open on it.

The shape of each question:

```
<The question, worded so that "yes" accepts the recommendation.>

I recommend <the answer>, because <the reason>. <The tradeoff that could change your mind.>
```

If a question turns on how something looks or feels, talking will not settle it. Build a small prototype he can try (`$ALEGRESTACK/playbooks/prototype.md`) and ask about that.

If an answer shows that an earlier answer should change, say so and reopen that branch with a question on the next frontier.

## Facts are your job, decisions are his

- Never ask Jorge for a fact that the code, the tracker, the documentation or a measurement can answer. Find it yourself.
- When a frontier question needs a fact, send a subagent with a fresh context to find it. Do not wait on that subagent for everything. A running search is an unsettled prerequisite: only the questions downstream of it wait. Ask him the next question that does not depend on it.
- How it is built is your call. Take it, and record it with its reason. Never ask Jorge a technical question.
- Ask Jorge only what a product owner decides: what a person gains and what is left out, who sees it, what a person notices at an edge, and what it is called.
- Those product decisions are his. Put each decision to him and wait. Never answer your own decision question, even when another skill or a ticket runs this interview and the task seems to give you permission to keep moving.
- Assume only the routine, and say what you assumed.

## When it is done

The interview is done when the frontier is empty: every branch of the tree visited, every fact the code, the tracker or a run can answer looked up, nothing silently assumed. A fact no source the session may use can reach is named with what blocks it, never left on a bare "not verified" list. Then give Jorge a plain summary of what you agreed, in at most ten short lines, and ask him to confirm that it is right. Do not act on the plan before he confirms.

There is no cap on the number of questions. If he tells you to wrap up, stop and accept the plan where it stands. If the interview runs very long, the scope is probably too big. Recommend splitting the work and grilling the pieces.

## Signs that it works

- Each message carries every independent frontier question, numbered, each with its recommendation, and "yes" accepts it.
- You look up facts (read files, send a subagent) instead of asking him.
- A later question is one that the first question could not have asked.
- It stops at the end and asks him to confirm the shared understanding, instead of starting work.

Adapted from Matt Pocock's skills (MIT): skills/productivity/grilling and docs/productivity/grilling.md, changed to one question at a time. See LICENSES/pocock.txt.
