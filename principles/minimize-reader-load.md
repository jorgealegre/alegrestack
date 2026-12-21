# minimize-reader-load

Use when: you review or shape code that is hard to trace.

Reader load is the work a reader must do to understand code. It has two independent axes: layers to trace between the question and the answer, and hidden or mutable state to hold in their head. Guard both. Count them, then collapse one-caller wrappers and shrink mutable scope.

- Collapse layers that only forward: wrappers with one caller, adapters with no second implementation, pass-through methods. Inline them. Try deleting or inlining a layer on paper.
- Shrink state scope: returns over mutations, locals over fields, fields over module state, module state over globals. Derive instead of sync.
- Name an invariant once at the boundary, not in every consumer.

The test: can a new reader answer "where does X come from?" and "what can change X?" in under 30 seconds? If not, cut layers or cut state.

Adapted from PStack (Lauren Tan, MIT): skills/principle-minimize-reader-load. See LICENSES/pstack.txt.
