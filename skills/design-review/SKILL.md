---
name: design-review
description: Review a rendered product flow for visual quality, usability, occlusion, accessibility, motion and performance before delivery or when a design feels wrong.
---

# Review the experience

Use the project's real verification path and existing design intent. A small fix needs the failing state, adjacent state and regression proof. For larger work, keep a baseline and a candidate with the same build conditions, content, device, size, theme and start. Use safe test data. Do not upload traces or screenshots to external services by default.

## Review from the outside in

Read the existing brief and the last decision. Ask whether the product helps with the right job, whether the journey preserves intent and whether the screen makes the decision clear. Check details last. Choose the most consequential [review lens](references/lenses.md) and one opposing constraint. For interaction regressions use [the journey checks](references/journey.md). Keep failure evidence even when a visual comparison looks good.

At close, record the outcome and contrary evidence in the project’s log or private brief. Keep explicit owner choices separate from measurements and hypotheses. Use the design-direction history helper for matched before and after frames. Only promote a candidate on explicit acceptance. A working build alone cannot settle taste.

After a design experiment, update the local taste record with the exact context, tradeoff and decision source. Use the promotion test in the installed design-direction skill’s shared lessons before changing a reusable rule. Report the evidence, what remains unknown and which tool actually ran. Skip empty ceremony on routine repairs.

## Watch the task

Capture a short run from entry through action, recovery and return. Pick the few frames that expose changes in attention. Inspect full frames first, then actual-size crops. Look once at speed and once slowly. For consequential decisions give independent reviewers the task, unlabelled variants and safe evidence, withholding the author's pitch. Split by question when independent judgment helps.

- **Operator.** What is next, what is risky, which facts are missing? Try two similar records, an interruption, a repeated action, a failure, back and undo. Record wrong choices, corrections, steps and what survives. Verify the actual result independently. Only people can supply human task times, confidence and preference.
- **Art director.** After a glance name the subject, first action and strongest visual feature. Compare to intent. Inspect text rhythm, numerals, alignment, image crops, negative space, line endings, copy, dark mode and the busiest frame. Identify something specific to keep. If every element competes, remove one treatment and look again.
- **Interaction and access.** Try keyboard focus, pointer, wheel, touch, long labels, enlarged text, zoom, screen reader names and announcements, contrast, reduced motion, safe areas, device changes and the on-screen keyboard as applicable. Test the last reachable row. Inspect start, midpoint, end and reversal. On real hardware check haptics, drag thresholds, scroll handoff and ease of cancellation. Mark unavailable senses untested.

Require each finding to cite a frame or time, the affected task, predicted consequence, smallest useful change and a retest. Resolve disagreement by reproducing it. A covered action, lost work, unreadable critical value or wrong recipient blocks delivery. Keep taste disagreements separate. Never average a failure into a score.

## Test the counterexample

Try the weakest credible record in the real parent width. Combine realistic long labels, uncertain data and an interruption. Recheck the answer on a second distribution. Verify a large value and a missing one separately. Look at the whole weakest layout at quarter size before the full-size read. Confirm that keyboard users can get the same facts as pointer users. When direction changes, check both the layout and the control origin. Release any drag, cancel, then immediately scroll.

For animation that may jump, [sample the reversal](references/reversal.md) at two different points. Check discrete layer order, clipping, focus and the final state even with motion off. Record whether a state change depends on an animation completion event.

## Check the judgment

Give a fresh reviewer only the actual task, the unlabelled frames and any non-negotiable constraints. For subtle visual issues include one earlier, verified critique from the same surface as an example. Ask for the first thing noticed, the answer to the task, one specific region or timecode and one disconfirming test. Require the reviewer to distinguish an observed defect from a hunch. Verify the claimed coordinates on the original at full size.

Compare that read with an unprompted attempt by a person when available. Record task accuracy and visual preference separately. If the person likes a version but makes a costly mistake, preserve the quality they like while fixing the source of confusion. If nobody tried it, label the result a hypothesis. When changing structure and color together, repeat in a shared palette before attributing the preference to either one. Retest with a fresh case to avoid showing the answer twice.

## Hunt defects the snapshots miss

Scroll a high-contrast row behind each sticky edge. Stop just before, halfway and after it crosses. Repeat while a toast, menu or keyboard is present. Check both ends of long content, large text and actual light and dark surfaces. A label can receive clicks while being blurred by a layer above it. Inspect stacking, clipping, safe-area offsets, masks and compositing. Disable exactly one suspected effect in a disposable run, hold geometry and scroll fixed and compare the same crop. Check the real browser or native compositor. A clean screenshot in another engine leaves the report open.

With a project Playwright page, import [scripts/probe.mjs](scripts/probe.mjs) by its resolved file path. Example inside a local test after navigating to the affected state, with a fresh temporary output directory per comparison.

```js
const result = await probe(page, ['header h1', '[data-testid="undo"]'])
if (!result.ok) throw new Error(JSON.stringify(result.issues))
await compare(page, 'header', 'header { backdrop-filter: none !important }', outputDir)
```

Use unique document CSS selectors expected fully visible. The probe samples hit stacks, temporarily enables pointer events to find painted overlays and reports geometry and overflow. Verify flags visually. Transparent regions and calc() corner radii can flag, thin overlaps, border-only layers, pseudo-elements, filters, frames and shadow DOM can escape. It cannot judge contrast, sharpness or taste. The pair helper scrolls the target into view if needed, disables screenshot animations and captures baseline.png and effect-off.png. Confirm the effect applied and the anchor stayed fixed. Keep a separate unmodified recording for timing. Run [scripts/test.mjs](scripts/test.mjs) with PLAYWRIGHT_ROOT set to an installed Playwright project with Chromium.

## Measure the part that feels wrong

1. Define trigger and end condition, e.g. press to first visible acknowledgement, then until the updated row can be used. Separate network wait, input delay, long work and paint. Compare cold and warm separately on the same hardware, power mode, build and refresh rate. Log raw samples, median, range, misses and sample count. Alternate order. Recheck without instrumentation.
2. Web: record Chrome Performance with screenshots across one interaction. Inspect Interactions, Main, Frames, paint and layout. Match a slow frame to its initiating work and change one cause. Playwright traces explain steps and state. Browser performance traces explain scheduling. [INP](https://web.dev/articles/inp) at the 75th percentile of field visits, segmented by device class, has a good threshold of 200 ms. A handful of automated clicks cannot establish it.
3. Native: profile a release-like build on device. Use [Instruments and SwiftUI](https://developer.apple.com/videos/play/wwdc2025/306/) for update groups, Time Profiler for hot paths, animation hitches for missed frames and GPU tools for costly materials or shaders. Compare the same scroll with effects off. On Android use System Trace and FrameTimeline. Do not extrapolate simulator timing to a phone.
4. Replay an immediate reversal and repeated gestures. Check that feedback starts where the person acted, tracks input, ends at the new state and remains understandable silently and with motion reduced. Follow [motion](https://developer.apple.com/design/human-interface-guidelines/motion) and [haptics](https://developer.apple.com/design/human-interface-guidelines/playing-haptics). Never infer the physical feel from a movie.

Close with the strongest observed difference, evidence, the unresolved risk and a recommendation. Keep the detailed record with the project. Add a fixture for each repeatable miss. Do not replace the baseline until someone has inspected what changed.
