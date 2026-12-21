---
name: how
description: Answer "how does X work" by delegating to one read-only subagent that explains the architecture; use for code walkthroughs before changing something, onboarding mental models, and placement questions ("where should this live", "which package owns this", "is this the right layer"); use why for motivation.
disable-model-invocation: true
---

# How

Explore the codebase to answer "how does X work?" questions. For "why is it like this?", use the **why** skill (`$ALEGRESTACK/skills/why/SKILL.md`). For "what could this break?", use **blast-radius**.

If the scope is ambiguous, state your interpretation and explore. The user can redirect you.

## 1. Explain

Spawn one subagent that explores and explains in one pass. It must not edit files: start it as an `alegre-scout`. Do not read the files yourself first. The subagent keeps the file reads out of the main session.

Give it the user's question and this brief:

> Read `$ALEGRESTACK/worker.md` before anything else. You are writing an architectural explanation for a senior engineer. Explore the codebase and write an explanation that a senior engineer unfamiliar with this area could read and walk away with a solid mental model. They should understand the architecture well enough to start working in it confidently. Trace one real input through its entry point to its result, and name which component owns each change of state. Cite real `file:line` locations. You have read-only access to the codebase.

## 2. Present

Present the subagent's output. Light edits for clarity, or context from the conversation, are fine. Do not substantially rewrite it.

Match the form to the ask. A walkthrough shows the mechanism. A how-to gives an action and a result the reader can check. A reference gives the exact contract and its limits.

Adapted from PStack (Lauren Tan, MIT): skills/how. See LICENSES/pstack.txt.
