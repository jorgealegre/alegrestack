# laziness-protocol

Use when: you refactor, judge diff size, or are tempted to add an abstraction, a layer, or signal threading.

Bias toward deletion and the smallest change that solves the problem.

- **Consolidate decisions.** Do not repeat the same choice in several places. Put it behind one source of truth and pass the result as a simple flag.
- **Minimize the diff.** Make the smallest change that solves the problem. Fewer lines beat "elegant" boilerplate.
- Before you add, ask whether deleting a step, changing a default, reusing existing code, or using the platform solves the whole request.

Adapted from PStack (Lauren Tan, MIT): skills/principle-laziness-protocol. See LICENSES/pstack.txt.
