# Check motion when a person reverses an action

Choose the element whose motion carries the interaction. Name what should happen when the person reverses the action. For a panel, the panel should return from its current position and finish in the closed state.

Replay the usual input on the running product first. Use the [frame diagnostic](../scripts/reversal.mjs) to inspect a position jump or an incomplete return on a single element. Run it on a dedicated Playwright page with safe data. Reset to the same closed state before each attempt.

```js
import { checkReversal } from './scripts/reversal.mjs'

const evidence = await checkReversal(page, {
  reset: async page => page.goto(localTestUrl),
  target: '#panel',
  open: '#open-panel',
  reverse: '#close-panel',
  opened: '#panel[data-state="open"]',
  closed: '#panel[data-state="closed"]',
  durationMs: 320,
  timeoutMs: 1500,
  tolerancePx: 1,
})
```

Use unique top-level document selectors. Opened and closed state markers must be mutually exclusive. The normal probe requires an active browser animation on the target and displacement beyond the position tolerance. A no-op, completed opening, opacity-only change or purely scripted transform can return `interruption-not-observed`. Never count this as a pass. Use a trace or application-specific observer for custom rendering. Keep the same element mounted and give it a measurable box throughout the motion. Match `opened` and `closed` against the product's state. Set `durationMs` to the normal opening duration. Choose a timeout that covers opening and return and a position tolerance that fits the design.

The diagnostic reverses on the first available animation frame at or after 30% and 70% of that configured duration. Compare `actualFraction` with the requested fraction and inspect the preceding samples. If the intended active portion was missed or the element had already stopped, repeat and report the observed time. The fractions use elapsed clock time. An eased transition can travel a different share of the distance at each fraction.

Read the raw `intervalMs` and `stepPx` values with the frame positions. Positions are the element's top-left corner in viewport CSS pixels. `beforeIndex` and `afterIndex` identify samples on either side of the reverse click in the same task. Check `immediateStepPx` and the first few subsequent steps against the adjacent movement. A frame with a longer interval can travel farther without a discontinuity. Inspect the animation in the browser when that distinction affects the decision.

Confirm `final.closed`, `final.returnedToStart`, and `final.animating`. The run completes after the closed state and starting position persist for two sampled frames without a running animation on the target. With reduced motion, the diagnostic waits for the opened state, reverses, and checks the same return conditions. Save each run's requested and actual interruption time, the surrounding frame evidence, and any incomplete state.

The diagnostic dispatches DOM clicks and samples with `requestAnimationFrame`. Use real pointer, touch, or keyboard input to verify input handling. Use a browser trace or device replay for compositor timing, paint, gestures, and perception. If the target is replaced or loses its box, report the lost position. The helper restores the page's default media preference when it finishes.
