# Translate the behavior

Start with the intention. An effect that protects a mouse path, a finger tracking an object and a keyboard focus ring can solve the same problem with different mechanics.

| Situation | Browser | Native | Reject or test |
| --- | --- | --- | --- |
| Nested choice | Prefer existing accessible components. If hover opens a submenu, protect travel toward its measured bounds and release on departure. | Tap disclosure or platform menu. Keyboard and pointer on tablets still matter. | Cross a sibling diagonally, pause, reverse, zoom, flip direction and use Escape. Never require hover. |
| Drag and release | Respect scroll, cancellation, capture loss and the browser back gesture. Provide explicit move controls. | Follow touch, carry velocity into settling, support immediate re-grab and system back. | Same position with a slow release and a fling. Cancel it, then repeat immediately. Avoid animating a finger with a timer. |
| Tactile feedback | Keep visible acknowledgement and a stable hit area. Browser vibration is optional and uneven. | Use semantic feedback for commitment or a meaningful threshold. A slot change can tick once. Keep visual and spoken state. | Test on physical hardware with effects on, off and unsupported. No success cue on request start. No continuous buzz on repeated input. |
| Shake | A shortcut only when motion access is appropriate. Keep an ordinary control and respect denial. | Check system undo, provide a visible equivalent, cancellation and a way to disable. | Test walking, setting down the device, denied sensors and accidental triggers. Never rely on shaking to proceed. |
| Light, material or distortion | A static asset or CSS may suffice. For a custom shader isolate the effect and suspend it offscreen. | Compare standard materials with Metal or the platform renderer. Protect labels from sampling and blur. | Check worst contrast, clipped edges, reduced transparency, thermal load and older GPU. Keep a static fallback. |
| Direction or delight | Preserve a shared object across states. Show an instantly usable alternative. | Prefer native transitions, system settings and the same accessibility identity. | Interrupt, reverse, repeat, switch modes and check focus. Disable nonessential effects for reduced motion. |

Treat timings, scale, radii, opacity and spring values from a clip as starting guesses. Try the actual distance and task frequency, and compare to no movement. A repeated command needs prompt feedback. A one-off spatial transition can afford more time if it helps orientation. A destructive action needs a safe path regardless of the animation.

For an expensive effect, compare the same build and input sequence with and without it under the same thermal and power conditions. Inspect missed frames, main-thread work, GPU time and energy while idle. Separate a recording of the motion from a trace of its cost. Test again without instrumentation.

[Apple motion](https://developer.apple.com/design/human-interface-guidelines/motion) · [Apple haptics](https://developer.apple.com/design/human-interface-guidelines/playing-haptics) · [Android haptics](https://developer.android.com/develop/ui/views/haptics/haptics-principles) · [W3C motion actuation](https://www.w3.org/WAI/WCAG21/Understanding/motion-actuation) · [W3C dragging](https://www.w3.org/WAI/WCAG22/Understanding/dragging-movements.html) · [Floating UI hover](https://floating-ui.com/docs/usehover)
