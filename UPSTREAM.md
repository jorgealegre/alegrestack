# Sources

AlegreStack adapts these sources in its own words and keeps their MIT notices in `LICENSES/`. Each adapted file ends with a line naming its source. The [crosswalk](docs/pstack-coverage.md) maps every upstream item to the stack file that holds it, and `checks/workflow.py` enforces it.

| Source | Pinned revision | What the stack takes |
| --- | --- | --- |
| [Lauren Tan's PStack](https://github.com/cursor/plugins/tree/ab87fbc2134ca71833bfb23e44ac4cb398960053/pstack) | cursor/plugins `ab87fbc2134ca71833bfb23e44ac4cb398960053`, read 2026-12-06; `pstack/` unchanged at `6e5454d` on 2026-12-21 | The command skills except automate-me, ketchup-video, make-bot-ui, poteto-help, reframe and setup-pstack, with no-prose inside the stack-health playbook; all 24 principles; the playbooks except autopilot-full, plus bugbot-triage; poteto-mode as START.md; poteto-agent and worker.md as worker.md; comment-sicko inside no-comments. |
| [Matt Pocock's skills](https://github.com/mattpocock/skills) | `6634aff` (read 2026-12-21) | `grilling` and `diagnosing-bugs`; the smell baseline in the review brief; the mock-drift rule in `tdd`. |
| [Ponytail](https://github.com/DietrichGebert/ponytail) | `c018488` (read 2026-12-21) | `skills/ponytail`, with its review, audit and debt modes; from `ponytail-task-to-pr`, the rejected findings in a re-review brief (`skills/alegre-review/references/triage.md`). |
| [Thermo-Nuclear code quality review](https://github.com/cursor/plugins/blob/ab87fbc2134ca71833bfb23e44ac4cb398960053/cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md) | cursor/plugins `ab87fbc2134ca71833bfb23e44ac4cb398960053` (identical at `e58dd04`; also shipped in Cursor's `thermos` plugin) | `skills/thermo-nuclear`, gated by alegre-review. |

To move a pin, read the upstream Git delta, adopt what is stronger, update the crosswalk rows it touches, and run `python3 checks/workflow.py`. The weekly run of `playbooks/stack-health.md` reads these deltas.

The communication guide combines Jorge's Plain style and his private "Talking to me" notes.
