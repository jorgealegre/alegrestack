# refactoring

Use when: the structure must change and the behavior must not. This is distinct from `feature`, which adds behavior, and `bug-fix`, which corrects it. It fits a focused-to-medium change.

You own the contract. The structure changes. The behavior does not.

If the cleanup reveals a missing feature or a real bug, split it out and ship the structural change first against the pinned contract. A redesign is allowed, but name it and route to `$ALEGRESTACK/playbooks/feature.md`. Large or cross-cutting structural work belongs to `$ALEGRESTACK/skills/figure-it-out/SKILL.md`. Copy these steps into your task list.

1. Pin the behavior contract first. Trace the affected subsystem to learn the contract. Name the observable behavior that must survive. Then write a characterization test, snapshot, or equivalence harness that captures current behavior at the public boundary before any structure moves. If the area has no coverage, write the pin before you touch structure. Type check and lint are not a pin.
2. Name the structure the code is missing, per `$ALEGRESTACK/principles/model-the-domain.md`. Boring code stays when the shape is already clear and local. The reshape must delete branches or invalid states, not add indirection.
3. Name the target shape. State what the module layout, types, and call graph should be if built today (`$ALEGRESTACK/principles/foundational-thinking.md`, `$ALEGRESTACK/principles/redesign-from-first-principles.md`). Sketch which callers and duplicate decisions disappear. If the target crosses a function boundary, run `$ALEGRESTACK/skills/architect/SKILL.md` for the shape before the move.
4. Subtract before you add. Delete dead code, collapse one-caller wrappers, drop redundant validators, and remove orphan references before you introduce the new shape (`$ALEGRESTACK/principles/subtract-before-you-add.md`). The smallest change that reaches the target shape ships (`$ALEGRESTACK/principles/laziness-protocol.md`). Revert a speculative cleanup that "might help".
5. Move in small behavior-preserving steps, each keeping the pin green. For API reshapes, migrate every caller and delete the old API in the same wave (`$ALEGRESTACK/principles/migrate-callers-then-delete-legacy-apis.md`). No compatibility shims, no parallel old-and-new paths. Spot-check every rename against the actual files. Renames silently miss usages in strings, prose, and back-references. Delegate the mechanical edits to a subagent with a specific scope (file paths, the names being moved, the behavior to hold). Start each subagent as the agent type for its job (`$ALEGRESTACK/START.md`, Subagents).
6. Prove behavior is unchanged on the real artifact, not "it compiles" (`$ALEGRESTACK/principles/prove-it-works.md`). For larger reshapes, run an equivalence check: a script that diffs old-versus-new outputs, a recorded baseline replayed against the new code, or a smoke run on the matching surface (`$ALEGRESTACK/skills/alegre-verify/SKILL.md`).
7. Confirm the change is worth keeping. The success measure is reduced reader load (`$ALEGRESTACK/principles/minimize-reader-load.md`). If the diff does not lower reader load somewhere, revert it.
8. Rebase into small ordered commits: a subtraction commit, then the reshape, then any follow-on cleanup. Shape them with `$ALEGRESTACK/principles/sequence-verifiable-units.md`, so each behavior-preserving slice stays green before the next. Run `$ALEGRESTACK/playbooks/opening-a-pr.md`.

**Reply:** the structure that changed, the pin you held it against, the equivalence proof, the reader-load delta, and what shipped and what got reverted. No new behavior.

Adapted from PStack (Lauren Tan, MIT): skills/poteto-mode/playbooks/refactoring.md. See LICENSES/pstack.txt.
