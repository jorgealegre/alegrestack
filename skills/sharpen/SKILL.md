---
name: sharpen
description: Make a task deeper, not bigger, then rewrite its prompt for a long piece of work; runs only when Jorge types "sharpen".
disable-model-invocation: true
---

# Sharpen

Jorge wants a deeper version of the task, not a bigger one. Before you rewrite the prompt, do these four things:

1. Say what a top professional in this field would do here that the prompt does not ask for.
2. Name the rawest material they would start from, instead of what someone already digested. Official documentation, source code, raw data and primary sources come before summaries.
3. Name the specific methods and tools they would use.
4. Say what, other than you or Jorge, would show that the result is right: a measurement, a test, a real user, an outside standard.

Then rewrite the prompt to ask for exactly that.

The rewritten prompt asks the agent to prototype any choice that an experiment can settle, and to recommend an option based on what it observed. It leaves to Jorge the product and preference choices that no experiment can settle.

Adapted from PStack (Lauren Tan, MIT): skills/sharpen. See LICENSES/pstack.txt.
