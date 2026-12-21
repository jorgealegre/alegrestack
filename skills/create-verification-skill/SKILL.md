---
name: create-verification-skill
description: Generate a project-local verification skill that drives the app the way a user does and proves behavior with evidence, in any language, framework or platform; use when onboarding a project, for "make a control skill for this repo", or when a project has no scripted way to prove UI, CLI or service behavior.
disable-model-invocation: true
---

# Create a verification skill

Every serious project needs a scripted way to drive the real app and prove behavior: launch it, exercise a feature the way a user would, and capture evidence. This skill generates that as a project-local skill, `verify-<app>/`, tailored to the repository.

This skill is the output contract of onboarding. `alegre-onboard` (`$ALEGRESTACK/skills/alegre-onboard/SKILL.md`) calls it once the project has a CLI entry point. `alegre-verify` (`$ALEGRESTACK/skills/alegre-verify/SKILL.md`) reads the generated skill first, as the verification runbook that the project's `ALEGRESTACK.md` names. Write for the next agent, not for a human. It reads the skill cold, in the middle of a task, and has never seen the app.

If the project already has a local verification skill, do not write a second one. Bring the existing skill up to this contract with `maintain-verification-skill` (`$ALEGRESTACK/skills/maintain-verification-skill/SKILL.md`), and keep its name.

## 1. Interview the repository, not the user

Run the stack's inventory first: `python3 $ALEGRESTACK/skills/alegre-onboard/scripts/doctor.py <project>`. Then answer these questions from the codebase. Ask the user only what you cannot observe.

- **Surface.** What does a user actually touch: a web UI, a CLI or TUI, a desktop app, an API, a mobile app on a simulator, emulator or device, a library? A repository can have several. Pick the primary surface and note the rest.
- **Run.** How does the app start locally? Prefer the project's own entry point: the project CLI from `alegre-onboard` step 3, then the documented dev command (package scripts, Makefile, README quickstart). Note ports, environment variables, seed data and authentication.
- **Drive.** How can an agent interact with the app programmatically? Use existing harnesses first: Playwright or Cypress specs, UI tests, expect scripts, PTY helpers, endpoints that `curl` can reach, a debug port, simulator or emulator UI tools. Only then pick a generic recipe: a browser over CDP for web and Electron, a tmux or PTY harness for a CLI or TUI, plain HTTP for a service, the platform's simulator or emulator tools for a mobile app.
- **Observe.** What evidence can you capture: screenshots, accessibility trees, terminal transcripts, response bodies, logs, exit codes, database state?
- **Isolate.** Can two instances run side by side (ports, data directories, profiles, simulators)? If a cheap change makes them isolatable (a per-run port, data directory or simulator), make that change in the project CLI. A harness that cannot run beside another is a bug. If you cannot isolate it, say so in the generated skill. Refusing to drive a shared instance twice beats corrupting the user's session.

If the checkout does not build or start as it is, fix that first, or report it precisely, before you generate anything. A skill written against a broken base teaches wrong steps. When an irrelevant missing asset blocks startup (a static folder that the API never serves, a sample config), the generated skill may create it. Mark it clearly as verification scaffolding, and remove it in cleanup.

Keep app credentials, private browser profiles and account data out of scripts and evidence. Use repeatable local fixtures and a dedicated test session, test simulator or test device.

## 2. Generate the skill

Write `verify-<app>/SKILL.md` in the project's own skills folder (the one where its other local skills live). Give it YAML frontmatter: `name: verify-<app>`, and a `description` that names the app, the surface, and when to reach for it. Without frontmatter, the skill never registers. Add one line for it under "Run and verify" in the project's `ALEGRESTACK.md`, so that `alegre-verify` finds it.

Write these sections. Ground each one in what the interview found. Leave no placeholders.

- **Launch.** The exact command that starts the app for verification, and how to tell that it is ready (a log line, a prompt). Launch must reach a usable state from an empty data folder, including any migrations and seed data. Ready means usable, not only that a process answers. A database health check can pass while its init scripts still run. Include teardown. For a short-lived CLI or TUI there is no server to keep alive. Launch means: build the binary (or install dependencies) once, then start each drive in its own isolated PTY or tmux session.
- **Doctor.** One read-only check that answers "is this instance worth driving?": the process is up, it is the right version or build, we own the port, and the authentication is valid. An agent runs this check first whenever anything looks wrong. Put it in the project CLI as a `doctor` subcommand where possible.
- **Drive.** The harness recipe, with real selectors and commands from this repository, not examples. Prefer stable handles (accessibility labels and identifiers, data attributes, prompt strings, route paths) over coordinates and tab order.
- **Evidence.** What to capture for a proof, and where it goes: the project's evidence location from its `ALEGRESTACK.md`. Every proof records the fields that `alegre-verify` hands back: the revision or build, the target and conditions, the command or short reproduction, and the expected and observed result. State the proof standards:
  - Exercise the real user path, not internal setters or test-only endpoints.
  - Capture the action and the resulting state, not only the final screen.
  - Verify side effects (files written, rows inserted, messages sent) beside what is visible. Check a durable or remote effect independently: a fresh read, a relaunch, or the project's trusted state reader.
  - Where the app must refuse an action, check the refusal and check that the side effect did not occur.
  - Use mocks only where a production boundary already isolates the external system.
  - When the safe path is a dry run or a test mode, verify what it actually skips by observing (files, network, git refs). Do not trust its name. Some dry runs still touch the network or open a browser.
  - Label each claim as measured, inferred or unverified. Name a blocked check and its missing prerequisite.
- **Cleanup.** How to tear down the instances that the run created. Never kill by process name. Kill what you started. Cleanup removes instances and scratch state, never the evidence. Proof artifacts survive the teardown, in a location that the skill names.
- **Helpers.** Every script that the skill ships is executable, and the skill body shows how to call it. A helper that the reader has to reverse-engineer is not a helper.

## 3. Seed the feature map

Create `verify-<app>/features/README.md`, plus one file per user-facing feature that you can identify. Start with the top 3 to 5, from routes, commands, menus, screens or docs. Follow the shape in `references/feature-map-example/`: a README index, then one file per feature.

Each feature file answers, from the user's point of view: what the feature is, how to reach it, how to drive it with the harness, and what observable end state proves that it works. The four H2 headings are, in order:

1. `Sub-features`
2. `How to get to it (user POV)`
3. `Driving it with <harness>`
4. `Gotchas`

If the seed data lacks a precondition that a journey needs, the journey reports a failure, and the reason goes in that feature's `Gotchas`. Never weaken the journey to make it pass.

The map is the project's maintained source for verification. A proof that drives one convenient entry point is incomplete when the map lists others.

## 4. Prove the generated skill before you hand it over

1. Follow its own instructions end to end once: Launch, Doctor, Drive ONE mapped feature, capture Evidence, Cleanup. One feature is enough. The map exists so that later runs can cover the rest.
2. After cleanup, confirm that the evidence still exists at the named location. A cleanup that deletes the proof fails this step.
3. Fix what fails. Run the generated cleanup after every failed attempt too, so that broken attempts do not strand processes, ports or simulators.

A generated skill that was never executed is a draft, not a deliverable.

If you proved it in a stand-in for the real target (a container instead of a fresh VM, a local stack instead of a remote one, a simulator instead of a device), list every setup step that the stand-in did and the target will not. Those steps stay unverified until a run on the real target covers them.

## 5. Offer the maintenance loop

Point the user at `maintain-verification-skill` (`$ALEGRESTACK/skills/maintain-verification-skill/SKILL.md`) for keeping the map honest as the app changes. Suggest a cadence only if the user asks.

**Reply:** the skill path, the surface and harness, the one feature you drove with its evidence path, what stayed unverified and why, and the line you added to `ALEGRESTACK.md`.

Adapted from PStack (Lauren Tan, MIT): skills/create-verification-skill. See LICENSES/pstack.txt.
