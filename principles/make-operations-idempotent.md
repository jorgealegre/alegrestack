# make-operations-idempotent

Use when: you design commands, lifecycle steps, or processing loops that run amid crashes, restarts, and retries. This matters most for sync, upload queues, recurring jobs, and migrations.

Design every state-changing operation to converge to the correct state however many times it runs and wherever the previous run stopped.

Derive each step from the state that exists, not from what the previous run meant to do. Read the current state, compare it to the goal, and apply only the difference.

Anything a run leaves behind (a lock, a temporary file, a half-written record, a claimed job) must be recognizable as stale by the next run, by evidence that holds wherever the previous run could have stopped. Write to a temporary path and rename it into place.

For a multistep write, consider interruption, retry, and overlapping work.

The test: what happens if this runs twice? What if the previous run crashed at every possible point? If the answer depends on what was left behind, add a reconciliation step.

Adapted from PStack (Lauren Tan, MIT): skills/principle-make-operations-idempotent. See LICENSES/pstack.txt.
