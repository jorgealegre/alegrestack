# Android emulator

Read the project's `ALEGRESTACK.md` for the SDK, AVD, JDK, build task, APK, package, activity, and evidence directory. The shared driver requires Python 3.9+, Android Platform Tools (`adb`), and the Android Emulator when booting an AVD. Put the SDK tools on PATH, pass `--sdk`, or set `ANDROID_HOME`. Use a configured `JAVA_HOME` if the project's Gradle wrapper needs a particular JDK.

Use a dedicated test AVD with disposable test state. The driver selects a booted or booting emulator by exact AVD name and checks a provided emulator serial against that name. Pass `--serial` or set `ANDROID_SERIAL` when more than one matches. To start a new instance, omit both. Boot is headless unless you pass `--window`. Boot preserves appearance and app state, so set the conditions the evidence requires.

From the project root:

```sh
driver=.alegrestack/skills/alegre-verify/scripts/android-drive.py
"$driver" --avd "$avd" boot
"$driver" --avd "$avd" status
"$driver" --avd "$avd" run --apk "$apk" --package "$package" --activity "$activity"
"$driver" --avd "$avd" appearance dark
"$driver" --avd "$avd" fontscale 2.0
"$driver" --avd "$avd" locale "$package" es-AR
"$driver" --avd "$avd" layout "$element_pattern"
"$driver" --avd "$avd" shot "$evidence/dark-large-es-AR.png" --package "$package"
"$driver" --avd "$avd" capture 5 "$evidence/gesture" --fps 30
"$driver" --avd "$avd" stop
```

- `run` installs the APK and cold-starts the exact component. For a build in the same invocation, add `--project "$android_project" --gradle-task "$task"` and give the APK path relative to your shell or as an absolute path. Keep the launch timing output with the build and target. Use [profiling](profiling.md) for device-performance claims.
- `appearance` and `fontscale` set system-wide test conditions. `locale` sets an installed app's language on Android 13 or later when the app supports the requested language. Pass `system` to clear the app override. Relaunch if the app applies the new configuration on launch. Record the actual rendered conditions and reset to the project's baseline when finished.
- On API 33 and later, `shot --package` reports the appearance setting, font scale, and app locale override.
- `layout` prints text, content descriptions, resource IDs, and bounds. Use stable identifiers when the project exposes them to UIAutomator. Inspect the screenshot and refresh the hierarchy after interaction. Use the project's runner to drive exact gestures. `snapshot NAME` saves the selected AVD's state, which can include signed-in test accounts and stored data.
- `capture` uses `ffmpeg` and `ffprobe` on PATH and writes video, numbered PNGs, and a contact sheet to a new or empty directory. Keep orientation fixed and pass a supported `--size WIDTHxHEIGHT` if the device encoder needs a smaller frame. Compare actual and requested duration, especially for a mostly still screen. See [motion analysis](visuals.md#record-and-measure-motion) for reading the capture.

[Android Debug Bridge](https://developer.android.com/tools/adb) · [Emulator command line](https://developer.android.com/studio/run/emulator-commandline) · [Emulator console](https://developer.android.com/studio/run/emulator-console)

The driver adapts Jorge's earlier private android-drive scripts.

Run the driver's device-free regression checks from the AlegreStack root with `python3 -m unittest discover -s skills/alegre-verify/tests`. These checks use Python's standard library and fixture SDK commands.
