# AlegreStack

AlegreStack is Jorge's shared agent workflow. Its rules live in [START.md](START.md), which every session reads first; they hold in this repository too. Product facts, accounts, delivery permissions and verification commands live with each consuming project, in its `ALEGRESTACK.md`.

To write or change a skill, a principle, a playbook or START.md, follow [authoring a skill](playbooks/authoring-a-skill.md). Keep one home per rule; other files point to it. When a change adopts or drops an upstream item, update [the crosswalk](docs/pstack-coverage.md).

Agents change this repository themselves, without asking (Jorge, 2026-11-20): commit, push, and tell Jorge in one line what changed and why. Ask first only for a standing requirement he has not asked for.

Before pushing, run every check: `python3 -m unittest discover -s checks`, `python3 checks/workflow.py`, `sh checks/install.sh`, `python3 checks/design.py` (with `PLAYWRIGHT_ROOT` set after a change to a design script) and `python3 checks/public.py --commits origin/main..HEAD`.

## This repository is public

Every file, commit message and pull request text here is public. Name no project, product, business, client, person other than Jorge and the upstream authors, ticket, server, private repository or absolute Mac path. Write the general rule and its reason; leave the identifying example out, and point at "the project's `ALEGRESTACK.md`" for project facts. Check a commit message or PR text before it goes out: `python3 checks/public.py --message "<text>"`. The check reads the private terms from this machine (the project registry and `~/.config/alegrestack/private-terms`), so it never lists them; add a new private term there, not here.

## Enforced by

| Rule | Check |
|---|---|
| Record `grilled` only once Jorge has answered. | The gated `grilled` stage refuses without `--answers "<where the answers are>"`. |
| Bring a project up to the baseline before other work in it. | The first-prompt hook names every item its settings call missing or leave out. Whether a named proof is real is a judgment call. |
| Give each design twin its own Opus or Sol proposal, then collect their reciprocal critiques. | `alegrestack twins` and the gated `twinned` stage check the four output references. |
| Start helpers with a pinned model. | The pre-guard hook rejects Astra from a helper session and unpinned native Codex or T3 helper launches. |
| Wait on long jobs with the host's wait tool, never a sleep. | The pre-guard hook rejects a `sleep` of 30 seconds or more, any `sleep` in a `while` or `until` loop, and a counted `for` loop (`$(seq ...)`, `{1..30}`, a list of numbers) whose own body has a `sleep` and a `break`, `exit` or `return` (a retry poll), in a command's own text, ssh's remote command, `bash -c`, `python -c` or a python here-document; one inside a script file is not checked. |
| Use [standing delegation permission](skills/second-opinion/SKILL.md#standing-delegation-permission) when briefing helpers on private project source. | [Shared helper brief](skills/next/references/delegation.md#brief-a-subagent). Data scope is a judgment call. |
