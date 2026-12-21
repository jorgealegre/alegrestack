# Profiling and stack traces

## Find a failure

1. Reproduce one failing action on the matching build. Capture the exact error, its stack, the time or correlation ID, and the inputs or conditions needed to replay it. Use the project's logs, debugger, or crash report for the process that raised it.
2. Resolve the stack against symbols or source maps for that build. Trace the earliest relevant error and cause chain across processes where the evidence supports it. Follow the first relevant project frames to the source. Use a breakpoint or targeted log when the stack alone leaves multiple explanations.
3. Rerun the action after a fix and check the user outcome as well as the error signal. Report the observed frame and trigger. Label any remaining explanation as inferred.

**Example.** When connecting a second display crashes the app, reproduce on the affected build, symbolize its crash report, and match the relevant frame to the display-change handler. Repeat the same connection on the fixed build and verify that the app continues to render on both screens.

## Measure a performance claim

1. Name the operation, metric, and expected result. Use the project benchmark or the appropriate recorder for the layer, such as a browser Performance trace, runtime CPU or heap profile, or platform profiler. Use a release or representative build for user-speed claims. Use a debug build with matching symbols when it helps find a cause.
2. Establish a comparable baseline. Keep revision pair, build mode, hardware or emulator, input, cache state, and network conditions explicit. Run enough comparable samples to show variation. Check warm and cold conditions separately where both matter.
3. Profile the same operation to locate the cost, then retake the comparison after the change. Record sample count, units, representative values or range, and measurement conditions. Label throttled or simulated conditions. A desktop trace can suggest where a phone spends time. Use [a representative device](devices.md) for a device-specific timing claim.

**Example.** For a slow list filter, run the same fixture and query on both revisions with the same build settings. Measure from input to displayed result across several runs. Inspect a trace around that interval for application work, rendering, and network delay, then report the observed timings with their conditions.

For a slow cold launch, compare system request-to-spawn with process-start-to-first-visible-frame. Archive a bounded test run, identify the app-specific process and signposts from ALEGRESTACK.md, and align timestamps across those phases. A startup metric beginning at process spawn misses time before the app starts. Correlate signing or other system events with this launch and process before attributing them. Keep product-specific signpost names and expected timings in the project.
