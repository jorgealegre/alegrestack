# Visuals, frames, and animation

The lasting proof of a visible change is a [snapshot test](snapshots.md). This guide covers what a person checks by eye before showing a render, and what a snapshot cannot hold: motion, touch and real devices.

- Use the target renderer with a representative fixture. Capture the same content, viewport or page size, theme, fonts, and scale for before and after comparisons. Wait for the content, fonts, and intended state. Inspect the actual screenshot, PDF page render, or exported video at the size a person will use.
- Check the part the change can affect. Look for clipping, overflow, obscured controls, layout shifts, illegible text, or visual states that misstate what can be done. Compare with the approved reference or unaffected neighboring states when applicable. Confirm that an updated snapshot shows the intended difference before accepting it.
- Never say a gesture or an animation works without a recording read frame by frame. Programmatic steps prove the state, not the feel: drive real touches, with touch indicators on when the project has them.
- For motion, play the interaction or export at normal speed. Inspect frames before the trigger, at meaningful intermediate points, and just after it settles. Check for jumps, overlap, incorrect ordering, and the final state. Where relevant, test interruption, repeated input, or reduced motion. A settled screenshot can establish the final layout.
- Use a screen recording or the project's frame capture or seek tools for a repeatable check. Record the timestamp or frame, viewport or export settings, and visible defect. If the claim is frame rate or dropped frames, measure on a representative target using [profiling](profiling.md).

**Example.** For a slide-in sheet, open it with the same content at the affected phone width. Inspect the start, midpoint, and end for clipping and misplaced overlays. Dismiss it before the transition settles if the control permits that, then verify focus and the final state.

## Check every render before showing it

Jorge is never the first to see a defect. Before you show a render, a screenshot or a preview, open it at full size and check every row or card against this list. Fix what fails, render again, and only then show it. Say which defects you found and fixed. The project's design-review rule adds the lines for its platform.

- **Truncation:** no ellipsis at the standard text size. If content must truncate, it is the least important text, on one element per row.
- **Wrapping:** no chip, label or number wraps at the standard size. A title wraps to two lines only where the design says so.
- **Cramming:** each side of a line holds one piece of information. If two things compete for a line, give one of them its own line.
- **Consistency:** repeated elements (chips, glyphs, amounts) share one size, one weight and one vertical alignment.
- **Color:** color adds meaning or focus. A tint on every row is decoration; remove it.
- **Both appearances:** light and dark, rendered and compared side by side.
- **Large text:** a large accessibility text size renders; nothing breaks inside a number; the layout stacks.
- **Locale:** each language the product ships renders where copy changed; longer strings still fit.
- **Numbers:** locale formatting matches across a row; digits align.
- **Sizes:** each screen size the project supports (its `ALEGRESTACK.md` names them).
- **Motion:** no title that vanishes, no flash, no jump, no page that lags the finger.

When a transition works, run a separate round whose only job is frame-by-frame polish of every transition, in both appearances: dump the frames, check each one, fix, record again. Do not mix that round with building.

## Record and measure motion

Use the simulator and project fixtures from `ALEGRESTACK.md`. On macOS, choose the project-approved Xcode and boot the intended simulator. Capture requires Python 3.9+, `xcrun simctl`, and `ffmpeg` on PATH. For an Android emulator, use [Android capture](android.md). For real iPhone interaction, use [alegre-phone](../../alegre-phone/SKILL.md).

```sh
tools=.alegrestack/skills/alegre-verify/scripts
"$tools/capture.py" "$simulator_udid" 5 "$evidence/gesture" 30
python3 -m venv "$motion_env"
"$motion_env/bin/python" -m pip install numpy pillow
"$motion_env/bin/python" "$tools/motion-metrics.py" "$evidence/gesture/frames" \
  --region 28,48,220,96 --ref 1 --scale 3 --fps 30 --strip --out "$evidence/metrics"
```

Run the capture while performing the interaction with the project's approved driver. Start with a new or empty output directory. A capture yields `capture.mp4`, a `frames/` directory, and `sheet.png`. The contact sheet samples every Nth frame for longer captures. Use the original PNGs around the event. Capture and analysis both default to 10 fps. Pass the same rate to both when overriding it. When a short capture only yields encoded frames at original cadence, use those frames for visual inspection and read actual timestamps from the video.

Analysis accepts PNGs in filename order. Set `--region` to a tight crop in pixels, or pass `--scale` as recorded pixels per point to work in points. `--ref` is the 1-based reference frame, ideally a quiet frame with a stable background. Use the same crop, scale, rate, and thresholds across runs. The CSV records sampled time, moving bounds relative to the crop, affected pixel count, mean luminance change since the last frame, horizontal band count, and flags. If requested, `strip.png` shows up to 24 cropped frames from flagged frames and their neighbors. Use a fresh output directory for each analysis whose artifacts you keep.

- A **snap** is a jump in the moving bounds. A **spike** is a frame change above the configured multiple of the median nontrivial change. A **ghost** flags separated horizontal bands that may be simultaneous content. A **still** region had no pixels above the contrast threshold against the reference.
- Confirm each flag against the video and full-size frames. Intended motion and multiple lines can trigger them. Use [performance profiling](profiling.md) to measure frame pacing, dropped frames, or device performance.

The capture and frame metrics adapt Jorge's earlier private motion helpers.
