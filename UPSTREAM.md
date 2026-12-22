# Sources

AlegreStack adapts these sources in its own words and keeps their MIT notices in `LICENSES/`. The design skills also carry copies of outside work, listed under [Design sources](#design-sources). Each adapted file ends with a line naming its source. The [crosswalk](docs/pstack-coverage.md) maps every upstream item to the stack file that holds it, and `checks/workflow.py` enforces it.

| Source | Pinned revision | What the stack takes |
| --- | --- | --- |
| [Lauren Tan's PStack](https://github.com/cursor/plugins/tree/ab87fbc2134ca71833bfb23e44ac4cb398960053/pstack) | cursor/plugins `ab87fbc2134ca71833bfb23e44ac4cb398960053`, read 2026-12-06; `pstack/` unchanged at `6e5454d` on 2026-12-21 | The command skills except automate-me, ketchup-video, make-bot-ui, poteto-help, reframe and setup-pstack, with no-prose inside the stack-health playbook; all 24 principles; the playbooks except autopilot-full, plus bugbot-triage; poteto-mode as START.md; poteto-agent and worker.md as worker.md; comment-sicko inside no-comments. |
| [Matt Pocock's skills](https://github.com/mattpocock/skills) | `6634aff` (read 2026-12-21) | `grilling` and `diagnosing-bugs`; the smell baseline in the review brief; the mock-drift rule in `tdd`. |
| [Ponytail](https://github.com/DietrichGebert/ponytail) | `c018488` (read 2026-12-21) | `skills/ponytail`, with its review, audit and debt modes; from `ponytail-task-to-pr`, the rejected findings in a re-review brief (`skills/alegre-review/references/triage.md`). |
| [Thermo-Nuclear code quality review](https://github.com/cursor/plugins/blob/ab87fbc2134ca71833bfb23e44ac4cb398960053/cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md) | cursor/plugins `ab87fbc2134ca71833bfb23e44ac4cb398960053` (identical at `e58dd04`; also shipped in Cursor's `thermos` plugin) | `skills/thermo-nuclear`, gated by alegre-review. |

## Design sources

The design skills are written in the stack's own words. Their [offline library](skills/design-direction/references/upstream.zip) also carries unmodified copies of selected text and data files from the sources below, each with its license inside. The [index](skills/design-direction/references/upstream.json) lists every file, its revision and its SHA-256. The stack's own MIT license does not cover these copies: each keeps its author's license. No author endorses the stack.

| Source | Pinned revision | License | Files |
| --- | --- | --- | --- |
| [Anthropic's frontend-design](https://github.com/anthropics/skills/tree/c82f95bc9d46711013adb11f692bcd915f559ce0) | `c82f95bc9d46711013adb11f692bcd915f559ce0` | Apache-2.0 ([text](LICENSES/design-frontend.txt)) | 2 |
| [Impeccable, by Paul Bakaus and contributors](https://github.com/pbakaus/impeccable/tree/ba1ff6f68a9f5ac8b0ef3275214765a0ec41a83f) | `ba1ff6f68a9f5ac8b0ef3275214765a0ec41a83f` | Apache-2.0 ([text](LICENSES/design-impeccable.txt), [notices](LICENSES/design-impeccable-notice.txt)) | 52 |
| [Taste Skill, by Leonxlnx](https://github.com/Leonxlnx/taste-skill/tree/bada7b70eb0c0f0d59ebfeac5c3022d54646b0eb) | `bada7b70eb0c0f0d59ebfeac5c3022d54646b0eb` | MIT ([text](LICENSES/design-taste.txt)) | 69 |
| [Emil Kowalski's skills](https://github.com/emilkowalski/skills/tree/82d613b20ae1ef6e8c1951232d8f8edabf784f95) | `82d613b20ae1ef6e8c1951232d8f8edabf784f95` | MIT ([text](LICENSES/design-emil.txt)) | 36 |
| [UI UX Pro Max, by Next Level Builder](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/379cf5c88b5e7978040eb244b8e1ad684e4e63f6) | `379cf5c88b5e7978040eb244b8e1ad684e4e63f6` | MIT ([text](LICENSES/design-pro-max.txt)) | 37 |
| [Unslop, by Damir Sokolovsky](https://github.com/heydamir/unslop/tree/7b01aa91a3f0074dadc00d6d4b3d098ab12dcbfd) | `7b01aa91a3f0074dadc00d6d4b3d098ab12dcbfd` | CC-BY-4.0 ([text](LICENSES/design-unslop.txt)) | 9 |
| [Charles Liu's skills](https://github.com/LemonFace0309/charles-skills/tree/2084012cdfe668fccddd97910e3a33da4610ebc2) | `2084012cdfe668fccddd97910e3a33da4610ebc2` | MIT ([text](LICENSES/design-charles.txt)) | 8 |
| [Paul Hudson's SwiftUI Agent Skill](https://github.com/twostraws/SwiftUI-Agent-Skill/tree/f2920b63995263f57b3e198674e89a602efba6d2) | `f2920b63995263f57b3e198674e89a602efba6d2` | MIT ([text](LICENSES/design-swiftui.txt)) | 14 |
| [Addy Osmani's agent skills](https://github.com/addyosmani/agent-skills/tree/6d9652ef3c1d10676d2bd61284e66c86cd3c6b41) | `6d9652ef3c1d10676d2bd61284e66c86cd3c6b41` | MIT ([text](LICENSES/design-access.txt)) | 3 |
| [Vercel Labs' Web Interface Guidelines](https://github.com/vercel-labs/web-interface-guidelines/tree/434b7f91364665f2f733b310ec54809bf8f37937) | `434b7f91364665f2f733b310ec54809bf8f37937` | MIT ([text](LICENSES/design-web.txt)) | 2 |

Unslop is under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and is included unchanged. The Charles Liu selection leaves out its adapted copy of Unslop and its separately licensed media.

To move a pin, read the upstream Git delta, adopt what is stronger, update the crosswalk rows it touches, and run `python3 checks/workflow.py`. The weekly run of `playbooks/stack-health.md` reads these deltas.

The communication guide combines Jorge's Plain style and his private "Talking to me" notes.
