---
name: alegre-onboard
description: Set up a codebase for agent-driven development and verification; use it when onboarding a project, giving it an operator CLI or a verification skill, or establishing repeatable browser, simulator or device checks.
---

# Onboard a project

For a user-facing surface, identify the maintained design source and one safe journey in the project settings. Point to the existing authority. The first visual task runs the intake of `$ALEGRESTACK/skills/design-direction/SKILL.md`.

The baseline below holds for every project. Size the rest of the setup to the project. A small project, such as a site for a friend's shop or a script for one person, gets the settings file, its tracker (the one it has; with none, Linear, or a markdown file in the repository when it has no Linear team), one verification path for its real surface, and the review route. Steps 3 and 4 below then cover only that one path; the rest waits until the project needs it. A product gets the whole list.

1. Read the project’s agent instructions, entry docs, and CI or test scripts. For an installation request, first follow “Migrate existing skills” below from the shared clone if a local next exists. Then use the install path in the [stack README](../../README.md). The installer writes a block in the project’s `AGENTS.md` that points agents at `.alegrestack/START.md`, then the project’s `ALEGRESTACK.md`. Reuse the existing Claude import of `AGENTS.md`, or add that same pointer to `CLAUDE.md`. Keep the app’s own commands, conventions, and permissions in the project.
2. Run `python3 <skill>/scripts/doctor.py <project>` from any directory for a bounded inventory. Confirm the app's real surfaces, supported environments, and local or test target from project evidence.
3. Reuse the project's CLI and runners. Extend the existing entry point to fill concrete gaps. If it has none, add one small repo-native CLI for starting the local app, seeding it when applicable, driving a real flow, and checking the result. [A runnable starter for a browser repo](references/project-cli.md) shows how to delegate to the existing dev and test commands. Build the scaffolding that makes a change easier to make and to prove: the CLI, seeds and fixtures, debug signals that drive the running app without its UI, loggers and capture scripts. Add to it whenever a later check would otherwise mean driving the app by hand. Keep it small, deterministic and plain, named by what it does, out of release builds, and listed in the project's docs.
4. Set up the smallest missing tool for each relevant surface using the project's locked versions and the official instructions below. Then exercise it. Use repeatable local fixtures and a dedicated test session or test device. Keep app credentials, private browser profiles, and account data out of scripts and evidence.
5. Drive one real task through the installed app or its normal endpoint using the project's entry point. Observe the effect independently through the rendered UI, a separate read request, or a fresh app launch, as the task warrants. Capture the command, target and expected and observed outcome. Run the project's targeted checks and resolve setup or verification failures within scope. Document the shortest path another agent can rerun. For a project-local verification skill, use `$ALEGRESTACK/skills/create-verification-skill/SKILL.md`, and keep it current with `$ALEGRESTACK/skills/maintain-verification-skill/SKILL.md`.
6. Make the test battery one command that starts every suite at once, each in its own process, with a timeout per suite, and records each suite's time. A suite that cannot run beside another is a harness bug: give it a per-run copy of its ports, files, locks and databases.
7. Install the stack's hooks for the host, as the [stack README](../../README.md) says: the session-start pointer to the stack and the merge guard that reads the review record.

## The baseline

A project below the baseline gets there before other changes to it (Jorge, 2026-12-28: "the first priority should always be getting the project on par with what the stack suggests"). The first-prompt hook names the gaps it reads in the `## Baseline` section of `ALEGRESTACK.md`. `next`, "Intake", says when that happens and what goes ahead of it.

| Item | It is there when |
| --- | --- |
| Tests on every change | The battery runs by itself on each push or PR, and a failure stops the change. |
| Linter | The language's usual linter runs in the battery with warnings as errors. |
| Comment check | A check in the battery refuses the comments `$ALEGRESTACK/skills/no-comments/SKILL.md` refuses. |
| Picture tests | The harness is in the battery with the main screens in it ([snapshot tests](../alegre-verify/references/snapshots.md)). Later changes add the screens they touch. |
| Real-use check | One written command or short path drives the running app through a real task. |
| Plan gate | `Gate paths` names the source folders. |

1. Check each item against the code and CI, never against what a rule says exists. Record what you ran or read.
2. Write each as its command or file in backticks, `missing` with its ticket, or `not needed: <reason>`. The hook takes anything else for a gap. A project with no screens needs no picture tests. Size alone is no reason.
3. Close the gaps, cheapest first, each as its own ticket through `next`, whose intake lets such a ticket straight through. See each new check fail once on a planted fault. An existing pile of violations is fixed in that change, or held by a list that can only shrink.
4. See the stack's hooks fire in this project: the first prompt names the gaps that are left.
5. Then do what Jorge asked for. Do not end the session on the setup.

**Only the tools it needs.** In the project's `.claude/settings.json`, turn off the plugins for platforms it does not have (`"enabledPlugins": {"<plugin>": false}`), and list by name the skills it seldom needs (`"skillOverrides": {"<skill>": "name-only"}`; `"on"` brings back one that the user settings list by name only). Every listed description takes room from the others. A skill listed by name alone still loads when it is called.

## Configure the project

Create or update the consuming Git root's `ALEGRESTACK.md` using the [project settings template](../../templates/ALEGRESTACK.md). The installer seeds a missing file. If an existing enrollment already has choices, reconcile them in place. Inspect current agent instructions, CI, helper scripts, ticket settings and release rules. Pre-fill what the evidence establishes. Ask the owner only about consequential missing or conflicting choices, giving your recommendation. Record the answer, verify the named check, and link any detailed local runbook. Update this file when the owner changes a setting; stack sync preserves it.

For each separately enrolled Git root record its scope, tracker (including none), ticket source and handoff, required commands, the battery command, target platforms, integrations, approval boundaries, CI jobs, delivery route, the security paths whose change needs a security pass, the review defaults, the ledger of misses every reader gets, the route to the other vendor when it is not the stack's default, where evidence is kept, and the skills to load for each area of the code. Use [Linear](../alegre-linear/SKILL.md) only when configured. Keep generic procedures in the stack. `AGENTS.md` and the host entry points refer to this one settings file. A new session must be able to select a task, identify its checks, and determine where it can ship from these facts.

Use [delivery](../alegre-deliver/SKILL.md) to wire up missing CI when the project calls for it. Check the trigger, run, revision and result using the project's own commands. Use [verification](../alegre-verify/SKILL.md) to turn a project's tests, device tools and instrumentation into runnable checks. Keep shared methods here and actual commands, roles, fixtures and CI ownership beside the code. Recheck the guide when a route, test entry point, or target changes.

## Migrate existing skills

Inventory local skills, helper scripts, scheduled jobs, hooks and CI in the parent and its app Git roots, including host-specific skill directories. Resolve aliases before editing. If a local `next` exists, read it **before** running install or sync. Transfer its project choices into `ALEGRESTACK.md`. Replace general steps and tools with their shared owners. Relocate any remaining project-specific helpers to a normal project tools directory, update and exercise their callers, then retire only the superseded skill entry. Preserve local edits and handle a shared symlink at its physical owner. Once the name is available, install the shared `next` as the only discoverable skill with that name; retire earlier `alegre-next` references and host-specific duplicates. A repo's local configuration never needs a skill wrapper.

Migrate every other local skill that overlaps a shared one the same way, not only `next`. Compare it clause by clause with its shared owner. Delete a general rule the shared skill already holds. Move a general rule it lacks into the shared skill at the source. Move project facts (tracker workspace and team, state names, routing, hosts, ports, commands) into `ALEGRESTACK.md`. A stricter project rule is a project choice: keep it and say which shared rule it narrows. The local skill keeps only procedures that exist for this project, names its shared owner at the top, and is deleted when nothing is left. `ALEGRESTACK.md` lists each kept skill with one line on what only it holds.

For other reusable automation, consult the [project-tool inventory](references/project-tools.md). Compare inputs, outputs and verification before retiring a local implementation. Run the installed route from a fresh checkout and show which local bindings it consumed. A missing runtime or hardware check stays visible in the settings.

## Adopt the shared review policy

During enrollment inspect the actual entry points: local ticket and review skills, PR templates, checklists, scripts, Actions triggers and required checks. Replace fixed personal reviewer panels and repeat-until-clean loops with a pointer to the [shared review policy](../alegre-review/SKILL.md). Existing domain checks supply evidence to the review. Keep genuine team, branch and release approvals explicit.

A normal PR gets a brief result and proof. Remove any CI job that generates a narrative review or review page, along with steps that wait for or download its artifact; when Jorge asks for one, the session writes it locally ([review](../alegre-review/SKILL.md#when-jorge-wants-to-see-the-code)). Tell Jorge which API secrets the removed jobs used, so he can delete them. If a branch rule requires the removed job, resolve that dependency through the project's authorized process.

Confirm both an ordinary change and a change with a distinct unresolved risk follow the same agent entry point and shared review rule. Show which local tests and merge permissions still apply. When a migration needs separate product PRs, report each one's status. Installing skill links alone does not change a remote workflow.

## Pick the applicable tools

| Surface | Setup and verification |
| --- | --- |
| Browser | Drive the rendered app with the available browser tool or the project's Playwright, Cypress or equivalent runner. Reuse its profiles, selectors and fixtures. For existing Playwright, install only the missing engine with the project's pinned CLI, such as `./node_modules/.bin/playwright install chromium`. Use Chrome DevTools or its MCP on an isolated project test profile for console, network, layout, and performance. Exercise a real interaction and inspect relevant errors or requests. [Playwright browsers](https://playwright.dev/docs/browsers) · [Chrome DevTools configuration](https://developer.chrome.com/docs/devtools/agents/get-started/configuration/) |
| iOS simulator | Use the project's supported Xcode, installed iOS runtime, and named test destination. List available devices with `xcrun simctl list devices available`. Boot the intended simulator if needed, run the repo's Xcode test/build command for its scheme, and drive the flow with the installed simulator UI tools or existing UI tests. Check the rendered result or expected app state. [Xcode CLI](https://developer.apple.com/documentation/xcode/xcode-command-line-tool-reference) |
| Android | Use the project's Gradle wrapper and matching SDK/API image, then select a dedicated emulator or authorized device explicitly. Boot an existing AVD when needed, check `adb devices`, and use the project's instrumentation, UI runner, or emulator UI to run the flow. [AVDs](https://developer.android.com/studio/run/managing-avds) · [ADB](https://developer.android.com/tools/adb) |
| Physical iPhone | When hardware matters, use an approved app-scoped device adapter and an explicitly authorized device and app. Use [alegre-phone](../alegre-phone/SKILL.md) to set up and operate the bundled device adapter. Configure only the project test app's bundle ID, keep strict system UI handling, and leave sensitive prompts to the owner. Use the adapter's guarded tools throughout and stop its helper when done. |

Keep the pinned stack current through the sync procedure in the [stack README](../../README.md). Review the changed pin and rerun an affected local check before the project adopts it.

## Read the doctor results

The doctor uses Python 3.9 or later. Run only the probes you need. Examples include `--probe chrome --probe playwright`, `--probe ios`, `--probe android`, or `--probe phone --phone-adapter /path/to/scripts/phone_mcp.py`. For Node Playwright, use `--package-dir` to select the package when needed and `--playwright-browser` for a specific engine.

Discovery reports **detected** when a launcher, declaration, or configured adapter exists. **Reachable** means the device or simulator control surface answered. **Tool-verified** means a browser tool completed an isolated smoke operation. Keep those results distinct from a completed project flow. A **blocked** requested probe exits with status 1. Use `--json` for automation.

Discovery runs no project scripts. Probes may launch a disposable browser, ask the local simulator service for an inventory, start ADB's local server, or call an explicitly configured adapter's status. They install no packages and boot no simulators. The physical-phone probe reports only readiness and helper status. If the current environment blocks hardware or browser access, record the concrete limit and continue with other applicable checks.

## Checklist

- [ ] `ALEGRESTACK.md` filled from evidence: tracker, commands, battery command, targets, delivery route, approval boundaries, security paths, review defaults, area skills.
- [ ] `AGENTS.md` and the host entry points point to `.alegrestack/AGENTS.md` and `ALEGRESTACK.md`.
- [ ] Local skills migrated: shared rules deleted locally, project facts moved, kept skills name their shared owner.
- [ ] Every baseline item proven, `missing` with a ticket, or `not needed` with a reason; gaps closed before other work.
- [ ] Plugins and skills for other platforms off or listed by name only.
- [ ] One real task driven through the app and observed independently.
- [ ] Battery runs every suite in parallel, each with a timeout.
- [ ] Stack hooks installed and seen firing (session start, merge guard).
- [ ] Doctor rerun with no blocked requested probe, or each limit recorded.
