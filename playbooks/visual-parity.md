# visual-parity

Use when: a component or screen must match a reference pixel for pixel (a migration between implementations, or a restyle that must not change the look).

You own pixel-exact equivalence. The baseline is the spec. You do not touch it. Equivalence is verified by image diff, not by eye. Copy these steps into your task list.

1. Establish the baseline first, before any migration: a visual regression harness that screenshots the current component across its states, plus the target when you match two implementations. Preserve the reference build or artifact, and pin the viewport, theme, content, and motion state. No baseline, no parity claim. This is a blocking prerequisite, not a follow-up.
2. State and hold the anti-shortcut clauses: no harness modifications, no baseline tampering, no component restructuring to make a diff pass. If the baseline looks wrong, stop and ask. Do not edit it.
3. Migrate one component at a time. Parallelize across worktrees, one owner per component (`$ALEGRESTACK/principles/separate-before-serializing-shared-state.md`). Shared primitives migrate first, as a blocking phase.
4. Verify each component against its baseline by image diff on the matching surface (`$ALEGRESTACK/skills/alegre-verify/SKILL.md`), comparing matched frames, including the transition. A nonzero diff is a fail. Investigate the pixel delta. Repeat per component until the diff is zero. Verify real input, focus, and navigation separately. Confirm that an updated snapshot shows the intended difference.
5. Run `$ALEGRESTACK/playbooks/opening-a-pr.md` per component or per safe batch.

**Reply:** the components migrated, the diff result for each, the baseline harness location, and what is left.

A design reference that sets a quality target rather than exact pixels goes in the spec's Done when, with the properties to match, and is checked through `$ALEGRESTACK/skills/alegre-verify/references/visuals.md`. This playbook's zero-diff rule is for pixel-exact work.

Adapted from PStack (Lauren Tan, MIT): skills/poteto-mode/playbooks/visual-parity.md. See LICENSES/pstack.txt.
