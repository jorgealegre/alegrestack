# prototype

Use when: a fork in the design can be settled by running something (a layout, an interaction, a density, a behavior, a timing, an approach). Prototype instead of asking a question.

You own the design decision, not the code. The prototype is a throwaway instrument. The real build follows `feature`.

This is the one playbook where the Laziness Protocol's "smallest change" and the verification bar invert. Speed over polish, code quality does not matter, no planning. The rigor is in picking the right design cheaply. Propose variations the user did not ask for, throw an approach away, and try another. Copy these steps into your task list.

A change in what people see or do follows `$ALEGRESTACK/playbooks/design.md`, and this playbook is its step 6. The flow and the look are already picked there, so do only steps 3, 5 and 6 here, on what is still open: behavior, motion and content. A throwaway needs screenshots and a driven interaction, never committed snapshots. Then return to the design playbook's review step, not to `feature`.

1. Scope the decision the prototype exists to make: which layout, which interaction, which density, or for an empirical fork which behavior, timing, or approach. No decision means no prototype. Route to `$ALEGRESTACK/playbooks/feature.md`.
2. Gather references when the design space is open. Search for prior art, summarize a moodboard of themes, palettes, and layouts, and let the user pick directions before you build. Skip this when the direction is set.
3. Build the throwaway in an isolated scratch directory, separate from production source. For a visual decision, use vanilla HTML/CSS/JS or the lightest stack that renders the idea, CDN dependencies, and a dev server with hot reload. For a behavioral or timing decision, use the smallest script that exercises the question. No production framework, no tests, no abstractions. A change to a screen of an app that exists starts from that app: its real screens (screenshots or the running build), its design system's colors, type, spacing and components, and realistic synthetic data. A generic mock is not a variant of the real app (Jorge, 2026-12-11: "doesn't feel at all like our app"). A redesign that Jorge wants from scratch is the exception: keep only what he names, and never pass the old look off as a new one.
4. When you compare alternatives, build them behind one switcher (buttons or a keypress), each variant labeled. This is `$ALEGRESTACK/principles/exhaust-the-design-space.md` made cheap.
5. Verify on the matching surface. For a visual decision, screenshot each variant and drive the interaction (`$ALEGRESTACK/skills/alegre-verify/SKILL.md`). For a behavioral or timing decision, observe the thing you are deciding by logging the timing, printing the output, or watching the render. The observation is the test here, not an assertion.
6. Before Jorge sees it, run next's ask check (`$ALEGRESTACK/skills/next/SKILL.md`, "When Jorge interrupts or changes direction") against each variant, and compare each with the real app. Fix what is missing first. Once the work is past grilling (where the project gates), an other-vendor reader (`$ALEGRESTACK/skills/second-opinion/SKILL.md`) does this check instead of the lead.
7. Present the alternatives, the tradeoffs, and one recommendation. The output is the decision plus the throwaway artifact, not shippable code. Hand the chosen direction to `$ALEGRESTACK/playbooks/feature.md` (or `$ALEGRESTACK/skills/architect/SKILL.md` for the shape) for the real build.

**Reply:** the variants explored, the evidence (screenshots for a visual decision, the observed output or timing for a behavioral one), the tradeoffs, your recommendation, and the scratch path. Say plainly that the prototype is throwaway.

Adapted from PStack (Lauren Tan, MIT): skills/poteto-mode/playbooks/prototype.md. See LICENSES/pstack.txt.
