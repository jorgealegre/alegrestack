# boundary-discipline

Use when: you wire validation, error handling, or framework adapters.

Validate, narrow types, and handle errors where data crosses a system boundary (CLI args, config files, external APIs, network). Inside the boundary, trust the types: no re-validation and no redundant nil checks. Parse raw data into domain types at the boundary, and keep transport and framework types out of the public surface. Business logic lives in pure functions with no framework dependencies. The shell that calls them is thin.

Keep normal reads simple. Do not add a check or a catch that repeats a boundary that is already proven.

Two tests:
1. Is this data crossing a boundary right now? If not, the validation is redundant.
2. Can this be a pure function the shell just calls? If yes, extract it.

Adapted from PStack (Lauren Tan, MIT): skills/principle-boundary-discipline. See LICENSES/pstack.txt.
