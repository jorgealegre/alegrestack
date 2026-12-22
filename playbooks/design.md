# design

Use when: what people see or do is new, redesigned or changed: a screen, a flow, a site, a chart, an interaction.

You own the process, and Jorge owns the picks. The steps run in order, because a skipped early step shows up later as a screen that looks like any other. Copy the steps for the size into your task list.

## Size

| Size | What | Steps |
| --- | --- | --- |
| Repair | A defect or a small fix inside an accepted design | 7, on the affected state and its neighbors |
| Change | One screen or interaction inside an accepted design | 1, 2, 6, 7, 8 |
| New | A new product, screen or flow, or a redesign | All of them |

A step outside the size is not a skip. A Change rests on a look Jorge already picked, so it needs no twins. If the pick no longer holds, it is New.

## Steps

| Step | Do | How | Jorge |
| --- | --- | --- | --- |
| 1. Brief | Say who it is for, the moment they open it, the decision they make, the costly mistake and what must survive an interruption. | `$ALEGRESTACK/skills/design-direction/SKILL.md`, its intake | Corrects it |
| 2. Facts | Measure what the real data supports, gaps included, before a field leads a screen. | `$ALEGRESTACK/skills/design-direction/references/coverage.md` | Nothing |
| 3. Flow | Map every screen from the reason someone opens the product to the job done, empty and error states included. For every label, state and alert, write the data behind it, how often it occurs in the real data and what happens when it is missing or wrong. One with no source is invented: measure it or take it out. Offer two ways to organize it. | `$ALEGRESTACK/skills/design-direction/references/structure.md` | Picks |
| 4. References | Study one whole flow from a good product, one from outside software and one counterexample. Save the link, what to borrow and where it breaks. | `$ALEGRESTACK/skills/design-direction/references/art.md` and its offline library | Points at what he likes |
| 5. Looks | Draw two or three looks that differ in composition, type and color, on the same screen with the same content. For a New design, an Opus and a Sol helper each draw at least one on their own (`$ALEGRESTACK/skills/second-opinion/SKILL.md`). | `$ALEGRESTACK/skills/design-direction/references/art.md` | Picks |
| 6. Prototype | Build the chosen look with real-length content, touch, motion, interruption and undo, in each language the product ships. | `$ALEGRESTACK/playbooks/prototype.md`, `$ALEGRESTACK/skills/design-direction/references/feel.md` and rows of `$ALEGRESTACK/skills/design-direction/references/craft.tsv` | Tries it on his device |
| 7. Review | Review the running flow, then give it to a fresh reader from the other vendor with the task and no pitch. Fix what they prove. | `$ALEGRESTACK/skills/design-review/SKILL.md` | Nothing |
| 8. Build | Put accepted pieces in the product's own design system, then build. | `$ALEGRESTACK/skills/design-direction/references/system.md`, then `$ALEGRESTACK/playbooks/feature.md` | Approves |
| 9. Learn | Record the pick and why. Send a lesson that travels to the shared file. | `$ALEGRESTACK/skills/design-direction/references/shared.md` | Nothing |

## Keep it visible

- The ticket holds one line per step of the size: done and where the evidence is, or skipped and why.
- Every design you show Jorge says which step it is and which steps were skipped. A skip he did not ask for is a gap to close, not a note.
- A design explains itself (Jorge, 2026-12-22: "explain a little bit the why behind … the choice we're making"). Beside it, for each part that matters: the use case, why this choice, how the product would know it, and what it cannot know. Example content shows only what the real data can produce.
- Show one thing at a time, with one task to try and what to look at. Look at it yourself first, at his screen's size, in light and dark.
- He tries a prototype as a page in his device's browser. Serve only invented data on the local network, and give him the address. Small stills can go in the chat.
- Go back to the earliest step that changed. A new flow means new looks. "It looks generic" means steps 4 and 5 again, not a new accent color.
- A look is not new when it reuses the old colors, type and components. Hold the look constant only to compare structures, and say so.

**Reply:** the step, the pick you need from Jorge, where to try it, and what is still unproven.
