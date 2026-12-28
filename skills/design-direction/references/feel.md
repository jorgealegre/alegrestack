# Motion, touch and creative effects

Start with a verb. Reveal a relationship, signal acceptance, resist beyond a limit or let the user explore. If the movement serves none of these, try removing it. A motion reference is an observation about one moment. Never infer pressure or tactile feel from video.

## Describe a single beat

Freeze before contact, first response, maximum displacement, release and rest. Write down the timestamp and anchor for each. Which layer stays still? Does the source remain visible? Check displacement against elapsed time rather than guessing a spring. Match the frames at the same physical size. At 60 fps a four-frame delay is about 67 ms, subject to capture and playback cadence. That alone says nothing about hardware input latency.

## Prototype interruption first

- A drag should follow the finger. Keep the grab offset. Decide what owns horizontal intent, vertical scroll, system back and nested gestures. Try a slow diagonal pickup and a fast reversal. Release at both sides of the commit threshold, release past it while flicking back (the item stays), and cancel halfway. The next drag must work immediately.
- For a transition between levels, give one layer ownership of the moving object. Match start and end geometry, corners, clipping and text. Keep the source hidden only while its replacement owns the image. On interruption continue from what is visible. Check the destination focus, browser back, keyboard escape and scroll restoration.
- For mouse and trackpad, test tiny wheel deltas, momentum, pointer exit, hover without click and zoom. Do not hijack page scrolling to demonstrate a scene. Keep a keyboard path. Test touch without hover.
- For a tactile event, tie one appropriate cue to a real threshold or outcome. Avoid repeating it with every update. Compare silent, haptics off and hardware in hand. An operation must be understandable without any of those signals.
- For shaders or layered blur, protect text and controls in their own readable layer. Record the worst contrast frame and the energy cost while idle. Stop invisible work. Compare a still, reduced transparency and reduced motion. A clip of a smooth run cannot establish a frame budget.

Compare natural speed, slowed playback, immediate repetition and effect disabled. Give the reviewer the exact gesture and first suspect frame. Use the performance section of design-review for traces. Keep the lower-cost version when the elaborate one adds no observable benefit.
