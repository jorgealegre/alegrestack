---
name: alegre-phone
description: Exercise a project flow on a real USB-connected iPhone; use it for device-only sign-in, hardware permissions, camera, push delivery, Live Activities, or on-device performance, and when someone asks to test on their phone.
---

# Verify on a physical iPhone

Use the adapter bundled in `scripts/phone_mcp.py`. Read the [Mac setup](references/setup.md) if the adapter is missing or the project or device has changed. Find the test build, its bundle ID, the approved device procedure and any test URL in the project's `ALEGRESTACK.md` or the verification guide it links. On Jorge's own cable-connected phone, driving the project's test app (screenshots, taps, typing, recordings) needs no ask each time; say afterwards what you did. On anyone else's phone, the holder authorizes the flow first. Confirm that the installed build and test account are the intended ones.

## Product previews on the phone

When Jorge wants to try an interaction on his iPhone, use a separately signed demo app beside his usual installation. Give it its own bundle ID, container and preferences. Start it on resettable local sample data. Reuse the product’s native components and keep sign-in, sync, analytics and shared entitlements out of the demo target. Wi-Fi may be needed for installation; the ordinary preview flow must work after the Mac disconnects.

When the behavior being tested requires a service, use a separate test account and an isolated test service, and tell Jorge what needs a connection. Verify the signed bundle, then report installation, launch and any observed interaction separately. An installed package alone proves only installation.

## Protect the holder's phone and data

The phone can be Jorge's own phone, with his real data on it.

- Never sign out, delete app data, delete the app, or stop Sign in with Apple on his real account.
- Never delete and reinstall the app, and never install over its real data a build that can erase or rewrite that data. Before a build that changes stored data goes on his phone, run the same build against a copy of his data on a simulator, as the project describes. Ask before any step that can lose his data.
- Undo every change you made on the phone that Jorge did not ask for (a setting, a permission, an app state), or tell him exactly what is left changed.
- For a permission prompt, choose the smallest grant ("Allow Once", "Don't Allow", "Only While Using") and say which you chose.
- Holding both volume buttons stops the automation. Tell the holder this before a long session.

## Steps

1. Call `phone_status`. Confirm the selected wired phone, its lock state, and that the allowlist holds only the project's test app. For mobile web, use an approved browser, test account and exact test URL. App consent cannot restrict a browser to one URL or tab.
2. Call `phone_start`. The device holder unlocks the phone and handles iOS trust, passcode and password prompts. Use `phone_launch` to open the test app and `phone_observe` before each input. Use the current labels or screenshot coordinates. Observe the outcome before you act again. Reopen the app to check persistence when the flow calls for it.
3. After `phone_type`, read the field back. Auto-Correction can change the typed text.
4. An Instruments capture plus a recording plus fast input can drop an automation request. If an action seems lost, observe the screen and continue from what it shows.
5. If the flow needs a second app such as Settings or Safari, name the app and why, and get a clear yes for that app. Call `phone_consent` with its bundle ID, the person's exact approval and the minutes needed. Consent ends after that time or when the MCP server exits. Revoke it when the step ends. Leave home and lock screen actions to the holder. The adapter permits a tap inside a recognized permission alert for the test app.
6. Give every wait and session a timeout.
7. Finish any recording or Instruments capture and call `phone_stop`, also on failure or handoff. Report the build, device class, relevant OS, flow and observed outcome, and what you changed on the phone and undid. Keep device identifiers and private screen contents out of shared evidence. If no authorized device is available, run the applicable simulator check and record what still needs hardware.

Use the [tool reference](references/tools.md) for recordings, measurements, prompts, reboot recovery and troubleshooting.

## Checklist

- [ ] `phone_status` read: the right phone, only the test app allowed.
- [ ] No sign-out, data deletion or reinstall over real data on Jorge's own phone.
- [ ] Each permission prompt answered with the smallest grant, and named.
- [ ] Typed text read back after `phone_type`.
- [ ] A second app used only with a clear yes for that app; consent revoked after the step.
- [ ] Every change Jorge did not ask for undone or reported.
- [ ] Recording and measurement finished; `phone_stop` called.
- [ ] Hand-back says what was done on the phone.

## Lessons

- 2026-11-22, iPhone Duo: only the outer screen answers WDA's hit test and app-relative coordinates, and `devicectl` captures the outer screen unless told which display. Open, that screen is dark: screenshots came back black, the app in front read as SpringBoard, and x/y taps missed. The adapter reads the lit screen from `devicectl device info displays`, captures it, and anchors x/y gestures on the app's window. The hinge angle is not readable over USB (UIKit's hinge API is in-app only), so posture means which screen is lit; a half-open phone reads as whichever screen iOS lit. Not yet checked on the device: a closed phone, a system permission alert while open, and recording while open.
- 2026-11-22, compared with mobile-mcp (mobile-next): on a real iPhone it needs its own agent app installed, so it is not a drop-in. Its positional element refs go stale after a layout change; keep tapping by label and index. Worth taking later if a test needs them: crash and device-log reading, long press and double tap, and a batch call.
