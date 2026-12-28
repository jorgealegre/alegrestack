---
name: architect
description: Sketch two shapes for a change (types, signatures, module boundaries) and pick one before writing code; use for "architect this", "design this", or any change that crosses a function boundary where jumping to code would lock in the wrong shape.
disable-model-invocation: true
---

# Architect

Use this before code that crosses a function boundary, and at spec time for any non-trivial ticket. The output is the shape on paper, not code.

0. Write down the user outcome, the real constraint, the simplest design worth trying, and what would disprove it.
1. Trace every system the change touches. Follow one real call from its entry point to the owner of the result. Name the writers, the stored values and the other readers of what will change. Background jobs, older saved data and other apps that read the same contract are callers too.
2. Sketch two different shapes. For each shape, write the types and the actual signatures (a generic noun that means two things in one context is qualified by the concept that owns it), the module boundaries, the legal state transitions and the component that owns each write. Say which state it owns, who writes it, who reads it, and what would disappear. Two shapes is the default. One shape is not a choice.
3. Try each interface at a real call site. Write the caller code that would use it. If the caller code is awkward, the shape is wrong.
4. Pick the shape that passes these three tests:
   - Each piece of state has one owner.
   - Each task has one way to do it.
   - Callers need to know the least.
5. Prefer a type, a schema constraint or existing platform behavior when it can state a rule once.
6. If workarounds repeat while you implement, stop and redesign the shape. Do not patch around it (`$ALEGRESTACK/principles/redesign-from-first-principles.md`).

When one uncertainty decides between the shapes, build a disposable prototype that answers only that question (`$ALEGRESTACK/playbooks/prototype.md`). For a large or contested design, run the **arena** skill (`$ALEGRESTACK/skills/arena/SKILL.md`) instead of sketching alone.

**Reply:** the two shapes as types and signatures, the caller code for each, the pick, and which of the three tests decided it.

Adapted from PStack (Lauren Tan, MIT): skills/architect. See LICENSES/pstack.txt.
