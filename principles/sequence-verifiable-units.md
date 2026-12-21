# sequence-verifiable-units

Use when: you do multi-step work (sweeps, migrations, runs of similar edits), and when you stack commits and PRs.

Break the work into small units that each end in a state you can check. Check each unit before the next, and do not advance until the current one is green. Order delivery so the sequence proves itself to a reviewer.

In a sweep, migration, or run of similar edits, each unit is a bracket: known-good state, one change, run the check, proceed. Run the per-unit check even when a tool does the edits. Do not batch the checks at the end.

Deliver in the order that proves the work: the failing test first, then the fix. The subtraction before the reshape. The baseline before the treatment. Each commit lands on its own.

Adapted from PStack (Lauren Tan, MIT): skills/principle-sequence-verifiable-units. See LICENSES/pstack.txt.
