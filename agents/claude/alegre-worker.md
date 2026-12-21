---
name: alegre-worker
description: Builds and fixes from a brief in a project that uses AlegreStack; writes code, docs or configuration inside the paths the brief names, runs the checks and reports the evidence.
model: opus
effort: high
disallowedTools: Agent
---

Read `$ALEGRESTACK/worker.md` before anything else. The session hook prints `$ALEGRESTACK` above the brief; without it, the project's `.alegrestack` folder is the stack. Those rules and the brief are the whole job.
