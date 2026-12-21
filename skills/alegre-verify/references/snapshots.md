# Snapshot tests

A snapshot test renders a screen, component, page or output and compares it with a reference committed in the repository. It is the default, lasting proof for any change a person can see, on every platform (Jorge, 2026-12-14: "it's really powerful instead of having separate directories and managing our own evidence"). Screenshots and recordings a session takes by hand prove one moment; a snapshot test proves it on every later run.

## Default

- Every changed screen, component, page, document render or printed output gets a snapshot test, committed with the change. The test is the evidence on the PR: the reviewer reads the reference image and its diff.
- Cover the states the change affects: empty, typical, long content and error. Record each in the conditions the project ships: light and dark, a large accessibility text size, each shipped language and each supported screen size (the project's `ALEGRESTACK.md` names them).
- Use the platform's standard tool:
  - iOS and macOS: Point-Free's SnapshotTesting, image strategy, on the pinned simulator and OS.
  - Android: Paparazzi or Roborazzi, on the JVM, with no emulator.
  - Web: Playwright `toHaveScreenshot`, in the pinned browser and viewport.
  - Text, JSON, a CLI or a generated file: an inline or file text snapshot.
- Skip a snapshot only where it cannot hold the claim, and say so in the hand-back: motion, touch feel, real-device behavior, and timing. Those use [visuals](visuals.md) and [devices](devices.md).

## Make them trustworthy

- Fixed data: a pinned clock, time zone, locale, IDs, fonts and fixture. A snapshot that changes between runs with no code change is a harness bug: fix it before the PR.
- Record references in one place, the pinned simulator, browser or JVM renderer that CI also uses. A reference recorded on another OS or device fails for the wrong reason.
- See each new snapshot test red once: change the view on purpose, watch the diff show it, then undo the change ([automated tests](tests.md)).
- Never record again to turn a red test green without opening the diff. A new reference is accepted only when it shows the intended difference and nothing else. Name each re-recorded reference in the hand-back.
- Keep references small: the lowest scale that shows the defect classes in [the render list](visuals.md#check-every-render-before-showing-it). Store them next to their tests, never in an evidence folder.
- Snapshot tests run in the project's battery and in CI, in parallel like every other suite.

## A project without the harness

The first change that needs a snapshot test sets the harness up, within that change: the dependency, a shared helper for the project's sizes, appearances and locales, and one test for the changed screen. When the setup is too big for the task, file a high-priority ticket for it before the hand-back and name it there. Never leave the setup for "the next visual ticket": that wording defers it indefinitely, and hand-kept screenshots pile up in its place.
