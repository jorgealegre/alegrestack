# guard-the-context-window

Use when: context is filling up (large outputs, long files, repeated reads, fan-out planning). This applies in every host, not only one.

**Why:** Context overflow degrades reasoning quality, creates compression artifacts, and halts progress.

**Pattern:**
- **Size phases and cap scope.** Limit files per phase, set turn budgets, account for mechanism costs.
- Route bulk to subagents (large traces, logs, transcripts, wide searches, long documents). Keep the reduced finding in the main thread, not the raw payload.
- Read narrow: search first, then read only the lines you need. Do not read a whole file or diff twice.
- Extract the relevant window of a large trace or log before you hand it to anyone.

Adapted from PStack (Lauren Tan, MIT): skills/principle-guard-the-context-window. See LICENSES/pstack.txt.
