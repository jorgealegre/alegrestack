---
name: why
description: Answer "why does X work this way", "why did we pick Y", a regression or postmortem question, or where a threshold came from, from the written record with citations; use "how" instead for runtime behavior.
disable-model-invocation: true
---

# Why

Answer from the record, not from the code.

1. Find the commits that introduced the target and each later change to it: `git log --follow -p -- <path>`, `git log -L <start>,<end>:<path>`, and `git blame` on the lines in question.
2. Read the PR discussion for each of those commits: `gh pr list --search <sha> --state all`, then `gh pr view <number> --comments`.
3. Read the tracker items those PRs link, and the decision record the project keeps (its `ALEGRESTACK.md` names the tracker).
4. If the trail is thin, look at other sources: design documents, chat threads linked from the tracker, upstream issues.

Cite what the authors wrote, with its source (commit, PR number, tracker item). Mark your own inferences as inferences. Keep the evidence apart from your reading of it. Say what the record does not answer.

**Reply:** the reason, with each claim cited or marked as an inference, then what the record leaves open.

Adapted from PStack (Lauren Tan, MIT): skills/why. See LICENSES/pstack.txt.
