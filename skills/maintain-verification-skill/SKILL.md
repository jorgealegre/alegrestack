---
name: maintain-verification-skill
description: A periodic pass that keeps a project's verification skill and feature map honest, with parallel source readers for each feature, one live session that drives every feature, and at most one change set of proven corrections; use for "maintain the verification skill" or "audit the verify skill".
disable-model-invocation: true
---

# Maintain a verification skill

A feature map rots the moment the app changes. This skill is the upkeep loop for a verification skill that `$ALEGRESTACK/skills/create-verification-skill/SKILL.md` made, or for any project-local verification skill with a feature map. The unit of rigor is the feature, not every sentence. Cover every feature file from source, and drive every feature live, without turning every bullet into a test.

When a route, a command or a state rule changes, compare three things separately: the documented path, the executable check and the live behavior. Update the owner that drifted.

## Outcomes

Pick one, and say which:

- **clean**: every feature got source and live coverage, and nothing is worth shipping. No branch, no change set.
- **changed**: one change set ships proven corrections to the docs, the harness or the map.
- **blocked**: coverage could not finish, or a proven fix could not ship safely. Say exactly what blocked it.

## Edit scope

Edit only the verification skill's own folder: its `SKILL.md`, its `features/` and any harness scripts it owns. Never edit product code during a run. When the map describes a behavior that the app no longer has, it is either doc drift (fix the map) or a product regression (report it, and do not hide it in the docs).

## Pass

0. **Find the target.** Find the verification skill to maintain: the project-local skill with launch and drive sections and a feature map. The project's `ALEGRESTACK.md` names where it lives. If there are several candidates, ask which one. If there is none, stop and point at `create-verification-skill`. Do not invent a target.
1. **Index hygiene.** Read the feature map's README and list its sibling files. Fix missing, extra, duplicate or dead entries. Keep this light. Do not generate an inventory.
2. **Source wave.** Start one read-only subagent for each feature file, all in one message, so they run in parallel. Each one explains "how does this user-facing feature work?" from the source code, flags likely doc drift with citations, and returns one short recipe for live verification. The subagents never drive the app and never edit files. Each returns: feature summary, source entry points, likely drift (or none), and one recipe.
3. **Reconcile.** Check that every feature file has a returned summary. Merge overlapping recipes into as few app states as practical. Spot-check the cited drift. Do not re-prove the clean claims. Look through recent changes for user-facing features that the map is missing. Require a concrete source path before you call one missing.
4. **Live pass.** It is required even when the source looks clean. The lead does all the driving. Follow the verification skill's own launch model: one long-lived instance driven one step at a time for servers and UIs, or a fresh isolated session for each drive for short-lived CLIs. The skill's launch section decides, not this one. Drive every feature at least once. Hold these three rules for the whole pass, whatever fails:
   1. Never drive an instance that you have not health-checked since it last did something surprising. Run the doctor before the first drive, on each fresh session where sessions are the unit, and again after any failed drive. Where the doctor cannot see the failure (a stuck UI state on a healthy process), reset to a known state or relaunch. Do not hope.
   2. The evidence captured so far survives every cleanup. Check it at its named location. Do not assume it.
   3. Nothing that a drive started outlives its use. Clean up the leftovers of a failed iteration, whether the session is stuck, exited or shared. For a shared instance, clean up the leftovers, not the instance.

   A doctor failure caused by drift in the skill is drift: fix it inside the edit scope and retry once. Restart only what the fix made stale. If it still fails, call the pass `blocked`. A feature that cannot be reached is `verified-unreachable` only with the concrete prerequisite (sign-in, entitlement, OS version, outside state) and the route you tried. If the map leaves out that prerequisite, that is drift. Drive every harness fix from triage live again before it ships. Do the final teardown after the last drive of the run, including those re-proofs, so that nothing outlives the run. The evidence stays, as the skill says.
5. **Triage.** A wrong or missing description of what the user sees is doc drift: fix it. Working behavior that the harness cannot drive is a harness gap: fix it. A harness fix follows the same rules as when the skill was made: scripts are executable, and the skill body documents how to call them. App behavior that is actually broken is a product gap: record it for Jorge as a tracker item, and keep it out of this change set.
6. **Ship or stop.** For `changed`: ship one change set of proven corrections, the way the project's `ALEGRESTACK.md` says such changes land. Reread every changed file first. For `clean` or `blocked`: ship nothing, and report the outcome and the coverage honestly.

Keep short run notes (features covered, unreachable prerequisites, confirmed drift, outcome) in a scratch location. Do not commit them.

Adapted from PStack (Lauren Tan, MIT): skills/maintain-verification-skill. See LICENSES/pstack.txt.
