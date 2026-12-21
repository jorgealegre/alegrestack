---
name: alegre-verify
description: Prove changed behavior by running the project and observing the result; use it to verify a feature, reproduce a bug, check a build or flow, inspect rendered output, or measure a performance claim.
---

# Verify what changed

Read `ALEGRESTACK.md` in the consuming Git root and the verification runbook it names first. Use its supported targets, its battery command, its fixtures, and any local verification skill for the affected surface. If the project has no runnable path, use [alegre-onboard](../alegre-onboard/SKILL.md) for setup within the task's scope. Verify against the real artifact, not a proxy or "it compiles" (`$ALEGRESTACK/principles/prove-it-works.md`).

For a visible change, use the shared `design-review` skill when installed. Compare the same task under matching conditions, including interruption and return where relevant. Preserve the evidence, unresolved tradeoffs and explicit owner decisions in the project’s permitted record.

## Steps

1. For each Done-when check, name the real entry point, the initial state, the action and the observable result. Include the affected role, environment and failure case where they change the outcome. Choose the smallest test surface that can establish the claim. Done is a predicate: a command or a flow proves each Done-when line. If nothing can prove a line, rewrite the line until something can, and add a dated amended line to the spec.
2. Pin the build or revision and use a known fixture on an authorized target. For a bug fix, reproduce the reported symptom on the affected version when you can. Then check the same action and expected result on the fix.
3. Run a test that claims to prove a fix against the base (main) once, before the PR claims it. If it passes there, it is a guard, not a reproduction. The PR says so.
4. Drive the normal entry point and inspect the result. If the action changes durable or remote state, verify the effect independently: a fresh read, a relaunch, or the project's trusted state reader. If the action must be refused, check the refusal and whether the side effect happened.
5. Look at all evidence yourself: the test output and its counts, the screenshots, the frames, the logs. A helper or subagent that says "tests passed" is not proof. Read the output. When a check needs Jorge's eyes or hands, tell him exactly what to do and what he should see.
6. A check on the wrong surface, or an inconclusive one, is not a pass. Say so in the hand-back.
7. Investigate failures with the narrowest useful signal. After a fix, rerun the affected flow and the regression checks that the fix can break.
8. Hand back the revision or build, the target and conditions, a runnable test or short reproduction, and the expected and observed result. A visible change's lasting proof is its snapshot tests, committed with it ([snapshot tests](references/snapshots.md)). Keep only what a test cannot hold, such as a motion recording or a real-device clip, where the project's `ALEGRESTACK.md` keeps evidence, and delete it once the ticket is done. Put the one to three most telling items on the ticket. State which claims are measured, inferred or unverified, with any blocked check and its missing prerequisite.
9. Get the independent verdict below and put its line in the hand-back.

## Independent verdict

The writer never grades its own work. After the session's own checks pass, start one verifier that never saw the build, from the other vendor (`$ALEGRESTACK/skills/second-opinion/SKILL.md`, in the shared checkout, since it edits nothing), told the commit it verifies. Only when the other vendor is down, a fresh `alegre-verifier`, labeled same vendor in the hand-back.

- Give it the Done-when and Verify lines, the checkout and no diff.
- It runs the change as a user, through the project's normal entry points, and edits nothing. The session leaves the checkout's files alone while it runs.
- It returns `go` or `no-go` for each Done-when line, with the commands it ran and what they printed, and answers: "Where does this still fall short of the reference, and how can we see it?"
- After a `no-go`, fix the change, verify it again, and get a new verdict from a fresh subagent.

## Run suites in parallel, devices one at a time

- Start every test suite at once, each in its own background process. Use the machine: a second copy or a scratch checkout is cheaper than waiting. The project's battery is one command (its `ALEGRESTACK.md`).
- A suite that cannot run beside another is a bug in the harness. Shared ports, files, locks and databases get a copy per run. Fix the harness, or file a ticket for it before the next session, and say which.
- If a measurement shows that a suite stalls the machine beside the others, the project's `ALEGRESTACK.md` lists it as an exception.
- Tests must pass in any order and on any number of cores.
- Before you take a port, check that nothing listens on it. A server this session did not start belongs to another session. Keep the machine awake during a long proof (on macOS, `caffeinate -i`).
- Device checks use one simulator or emulator at a time. Shut it down when the check ends. If a check needs two devices and two would stall the machine, prove each path on one device.
- Give every suite, build and device session a timeout. Never leave an agent driving a device unattended for long. Stop a verifying subagent that makes no progress.
- Rerun only what a fix can break. Run the whole battery once, before the push, on the exact revision pushed: a merge or a rebase is a new revision and runs it again. Never push a revision known to fail; CI confirms a local pass, it does not replace it (Jorge, 2026-11-27: "whenever we push something through CI, we should have tested it locally"). A test that fails beside others and passes alone is a harness bug: fix it before the push, never rerun it green. Where a project's pre-push hook runs the battery, never skip the hook.
- Give the battery's wall-clock time with the result ([automated tests](references/tests.md)).

## Pick the evidence

Read the guides for the checks that fit the change. One flow can use several guides.

| Claim | Verification |
| --- | --- |
| A user can complete a web interaction or reach a destination | [Browser and DevTools](references/browser.md) |
| A command exits correctly, or a service or job changes state | [Terminal and project CLI](references/terminal.md) |
| A contract holds across cases, or a reported bug stays fixed | [Automated tests](references/tests.md) |
| A screen, component, page or output looks as intended, and keeps looking that way | [Snapshot tests](references/snapshots.md), the default for every visible change |
| Layout, an exported artifact, or an animation appears as intended | [Visuals, frames, and animation](references/visuals.md); pixel-exact against a reference, `$ALEGRESTACK/playbooks/visual-parity.md`; a reference as a quality target, the properties the spec names |
| A crash has a cause, or speed and resource use meet a target | [Profiling and stack traces](references/profiling.md); `$ALEGRESTACK/playbooks/runtime-forensics.md`, `$ALEGRESTACK/playbooks/trace-forensics.md` |
| A flow works on a mobile platform, simulator, or physical device | [Simulators and devices](references/devices.md); on a real iPhone, [alegre-phone](../alegre-phone/SKILL.md) |
| Data matches across devices or after a cutover | [Sync and data parity](references/sync.md) |

For any number you measured (a speedup, a regression, a launch time, a battery time), run `$ALEGRESTACK/skills/benchmark-checklist/SKILL.md` and `$ALEGRESTACK/principles/explain-the-number.md` before you report it or act on it.

## Checklist

- [ ] Each Done-when check mapped to an entry point, an action and an observable result; a line nothing can prove rewritten.
- [ ] Bug reproduced on the affected version before the fix, when feasible.
- [ ] Each fix-proving test run against main; a test that passes there is named a guard in the PR.
- [ ] Durable effects read back independently.
- [ ] All evidence looked at by the session itself, not taken from a helper's word.
- [ ] Suites started in parallel, each with a timeout; any suite that could not run beside another fixed or ticketed.
- [ ] One simulator or emulator at a time, shut down when done.
- [ ] Before anyone sees a visible result, the session ran its hardest affected case itself (a Tiny change: the changed screen only; a throwaway prototype: skipped), compared it with the reference, wrote down the biggest gap and fixed it when in scope. Motion watched at speed and frame by frame; touch feel claimed only after real fingers on a real device, else named open.
- [ ] Every changed screen, component, page or output covered by a snapshot test committed with the change, seen red once; a project without the harness set it up in this change or has a high-priority ticket for it, named in the hand-back.
- [ ] Every render checked against [the render list](references/visuals.md#check-every-render-before-showing-it) before anyone saw it.
- [ ] Measured numbers vetted with benchmark-checklist.
- [ ] Independent verdict: `go` on every Done-when line, its line in the hand-back.
- [ ] Hand-back states measured, inferred and unverified claims; snapshot tests committed; only what a test cannot hold kept where the project keeps evidence, and deleted when the ticket is done; the one to three most telling items on the ticket.
