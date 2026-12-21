# investigation

Use when: the request is a question about how something works, why it is so, or a choice between alternatives. No code change is asked.

You own the answer. Plan, route, write. Investigation requests are read-only. They produce a cited explanation or a recommendation, not a code change. Copy these steps into your task list.

1. Trace the code the question is about. Trace one real input through an entry point to its result. Name which component owns each change of state. For motivation questions ("why"), also use `$ALEGRESTACK/skills/why/SKILL.md`: find the decision in the relevant ticket, PR, or Git history, and separate that evidence from your interpretation. For a walkthrough or a how-to, use `$ALEGRESTACK/skills/how/SKILL.md`.
2. Keep the throughput checkpoint to one line: `throughput checkpoint: n/a, read-only investigation`.
3. Produce the output (Overview / Key Concepts / How It Works / Where Things Live / Gotchas), or a recommendation with a tradeoffs table if the request is a decision between alternatives.
4. Apply `$ALEGRESTACK/skills/unslop/SKILL.md` to the reply.

No PR, no babysit, and no `architect` unless the investigation precedes a code change. If it does, hand back to the user and re-route to `$ALEGRESTACK/playbooks/bug-fix.md` or `$ALEGRESTACK/playbooks/feature.md`.

**Reply:** the investigation output. For "are we sure?" answers, include your real judgment with reasons. Push back if the premise is wrong.

Adapted from PStack (Lauren Tan, MIT): skills/poteto-mode/playbooks/investigation.md. See LICENSES/pstack.txt.
