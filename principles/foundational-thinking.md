# foundational-thinking

Use when: before you write logic (choosing core types and data structures, sequencing scaffold-versus-feature work, asking what concurrent actors share).

Get the data shape right before you write logic, so the downstream code becomes obvious. Define core types early, trace every access pattern, and choose structures that match the dominant paths. DRY the structure, not every line.

Before you share state between actors, ask what happens if another actor modifies it concurrently. If the answer is not "nothing", isolate (see `$ALEGRESTACK/principles/separate-before-serializing-shared-state.md`). Name where the state belongs, the rule that keeps it valid, and the interface a caller would use.

Scaffold first. Whatever helps every later phase (CI, tests, shared types) goes first, after you remove dead code. Keep commits small and single-purpose.

Adapted from PStack (Lauren Tan, MIT): skills/principle-foundational-thinking. See LICENSES/pstack.txt.
