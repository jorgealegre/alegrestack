# iOS Simulator and Xcode

Read the project's `ALEGRESTACK.md` for its Xcode version, workspace or project, scheme, test plan, bundle ID, simulator runtime, fixtures, and permitted runner. Use [alegre-phone](../../alegre-phone/SKILL.md) for a physical iPhone. Keep signing, account and release procedures with the project.

1. Pick the lightest check that proves the claim. Use targeted tests for logic and persistence, previews for isolated layout, and a simulator test or real interaction for navigation and gestures. For sharing or sync, start from isolated fixtures on two approved targets and observe the change on both.
2. Build and install the intended test configuration. In an approved Xcode adapter, discover the actual tool schema, open the workspace, select the scheme and exact destination, build or run, and read the targeted test results and launch console. Where the project uses the CLI, select the same inputs with `xcodebuild`. Retain the result bundle for a failure.
3. Start from the test fixture and normal entry point. Use an accessibility identifier or a fresh UI hierarchy to locate elements. Refresh the hierarchy after navigation and reacquire any interaction session invalidated by rebuilding or relaunching. End the interaction session when finished.
4. Save evidence that fits the claim. Inspect the visible result, capture logs for the affected subsystem, and confirm durable writes with a fresh launch or the project's read-only verifier. Use [the capture tool](visuals.md#record-and-measure-motion) for transitions and repeated gestures.

For a project that permits the CLI, these examples use project-supplied variables:

```sh
xcrun simctl list devices booted --json
xcodebuild -workspace "$workspace" -scheme "$scheme" \
  -destination "platform=iOS Simulator,id=$simulator_id" \
  -only-testing:"$test_identifier" -resultBundlePath "$results" test
xcrun simctl install "$simulator_id" "$app_bundle"
xcrun simctl launch "$simulator_id" "$bundle_id"
xcrun simctl io "$simulator_id" screenshot "$screenshot"
xcrun simctl get_app_container "$simulator_id" "$bundle_id" data
```

Use `-project` for a project file, a fresh path for the result bundle, and omit `-only-testing` to run the scheme's full test selection. Use an installed simulator build for `simctl launch`. Resolve the data container after each install. Keep database paths, queries, fixtures, logging predicates, and any debug entry points in the consuming project. For cold-launch analysis, identify the user-visible start and end markers and confirm they refer to the same launch before comparing timestamps. See [profiling](profiling.md).

The simulator workflow draws on Jorge's earlier private verifier and Xcode recipes. [Running tests and interpreting results](https://developer.apple.com/documentation/xcode/running-tests-and-interpreting-results)
