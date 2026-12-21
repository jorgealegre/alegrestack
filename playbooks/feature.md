# feature

Use when: you add new behavior to an existing product.

You own the design. Plan, review, verify. Delegate implementation. Stay in the lead. Copy these steps into your task list.

1. Trace the affected subsystem.
2. Run `$ALEGRESTACK/skills/architect/SKILL.md` for the shape.
3. Write the throughput checkpoint as four task items. A dimension that genuinely does not apply (single file, no fan-out) keeps its item with `n/a: <reason>` rather than being dropped:
   - **Blocking first steps.** Gates run before fan-out.
   - **Independent workstreams.** Disjoint files, services, or layers parallelize. Shared writes serialize.
   - **Shared mutable state.** Default to splitting the target (`$ALEGRESTACK/principles/separate-before-serializing-shared-state.md`). Serialize only for real invariants.
   - **Smallest safe decomposition.** If one worker is best, name why.
4. Delegate code-writing to a subagent with a specific scope: file paths, the named data shape and its organizing structure per `$ALEGRESTACK/principles/model-the-domain.md` (a state machine over scattered booleans, a table or registry over branching, a typed model over repeated shape assumptions), chosen before the delegate writes logic, and success criteria. Start each subagent as the agent type for its job (`$ALEGRESTACK/START.md`, Subagents). When the work is Risky (the size table in `$ALEGRESTACK/skills/next/SKILL.md`) and the implementation admits multiple valid shapes (error handling, abstraction layer, test structure), or when Jorge asks, delegate through `$ALEGRESTACK/skills/arena/SKILL.md` instead, so the runners surface the alternatives and the cross-judge guards the pick. A subagent that is forbidden to spawn satisfies this by owning the diff directly with the same review separation. Send no "standing by" reply that waits on a nested agent. Make surgical edits, and re-ground against the source for upstream-derived files. Port shared-primitive improvements to all consumers and verify each. Commit liberally.
5. Verify on the matching surface (`$ALEGRESTACK/skills/alegre-verify/SKILL.md`). "Inconclusive" or wrong-surface is not a pass. Flag it.
6. Rebase into small, ordered commits. Stack follow-ups. Use `$ALEGRESTACK/principles/sequence-verifiable-units.md`: build, verify, and commit each small unit before the next.
7. If the design is contested, run `$ALEGRESTACK/skills/interrogate/SKILL.md` before shipping.
8. Run `$ALEGRESTACK/playbooks/opening-a-pr.md`.

Code-coupled work (one feature, one migration) goes to a single owner with the checkpoint inline. That owner fans out internally after the blocking phase. Parent-level fan-out is for slices that produce independent artifacts (audits, cross-subsystem investigations, competing experiments). Rewrite the checkpoint at phase boundaries. Spawn a fresh owner rather than chaining interrupts. When a new objective changes a worker's task, give it a fresh brief and a base revision.

**Reply:** what you built, what you chose and why, the throughput checkpoint, and open decisions. Use tables for design alternatives.

Adapted from PStack (Lauren Tan, MIT): skills/poteto-mode/playbooks/feature.md. See LICENSES/pstack.txt.
