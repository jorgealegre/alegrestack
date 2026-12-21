# separate-before-serializing-shared-state

Use when: concurrent actors might write to the same file, branch, key, port, database, or state object.

Eliminate the sharing first. Serialize structurally only when one shared writer is a real invariant.

When concurrent actors might write the same file, branch, key, or object, first ask whether they need one shared object or are publishing independent facts. Default to giving each actor its own file, key, branch, worktree, port, or state directory, and merge only where the state is read. Two workers writing their own field into one `state.json` is still shared mutation.

Only when one shared write target is a real invariant, serialize access structurally (a lockfile, a single writer, sequential phases, compare-and-swap). Instructions are not concurrency control, and "we need a lock" is a smell to check first.

Adapted from PStack (Lauren Tan, MIT): skills/principle-separate-before-serializing-shared-state. See LICENSES/pstack.txt.
