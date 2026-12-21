# Phone operations

| Tools | Use |
| --- | --- |
| `phone_status`, `phone_start`, `phone_stop` | Inspect, start and stop the helper. Status shows a held call and its age without waiting on the phone operation lock. |
| `phone_observe`, `phone_screenshot` | Read labels and rectangles in points. `screenshot=true` adds an image and pixel-to-point scale. `phone_screenshot` also works via Apple tooling with the helper stopped. Capture only an authorized test screen. On an iPhone Duo, status, observe and screenshot report `posture`: `open` when the inner screen is lit, `closed` when the outer one is. |
| `phone_tap`, `phone_swipe`, `phone_type`, `phone_button`, `phone_launch` | Use a current label or point. A swipe direction is the finger's motion. Typing refuses password fields and passcode prompts. `phone_button` supports Home and volume. Before an explicit restart, confirm the selected build. |
| `phone_wait`, `phone_wait_for` | Wait for text or watch a physical step. `phone_wait_for` supports `locked`, `unlocked`, `home`, `app`, `text`, and `text_gone`. Pass a short `cue` when you need the person's hands. |
| `phone_record_start`, `phone_record_stop` | Capture the entire screen to MP4 using patched WebDriverAgent and ffmpeg. Start after the test app is in front. Stop before leaving the test context. |
| `phone_measure_start`, `phone_measure_stop` | Record with Instruments. Pass the test build's exact process name to select CPU and memory results. Thermal state is device-wide and the trace can contain other process names. Allow about ten seconds for Instruments to start before exercising the flow. |
| `phone_checkpoint`, `phone_reboot`, `phone_resume` | Journal enough to resume a test across an authorized device reboot. After a reboot the holder unlocks the phone. If the wait expires, return to `phone_resume` after unlock. |
| `phone_consent`, `phone_revoke`, `phone_say` | Manage app consent in the current MCP session or speak a local cue of a few words. `PHONE_USE_VOICE=off` mutes voice. |

A screenshot, screen recording, or access to a browser can expose personal content. The input allowlist does not crop screen captures or isolate browser tabs. Keep logs and recordings private and redact them before sharing. Tool outputs go to the configured agent host.

The adapter serializes actions across sessions sharing the state directory. Each source read is bounded. Cancel a stuck call in the host or use `phone_stop`. Starting another action supersedes an abandoned wait. If a WDA screen read times out on a large page, use a current screenshot of the authorized test screen or ask the holder to scroll. The WDA runner only listens on the phone's loopback forwarded over USB, or on the phone side of the CoreDevice cable tunnel.

With no MCP registration, run a single command via the same adapter and local environment.

```sh
python3 "$PHONE_SKILL/scripts/phone_mcp.py" phone_status
python3 "$PHONE_SKILL/scripts/phone_mcp.py" phone_start
python3 "$PHONE_SKILL/scripts/phone_mcp.py" phone_observe
python3 "$PHONE_SKILL/scripts/phone_mcp.py" phone_stop
```

Separate CLI calls share the helper, and a CLI-started helper stays up until explicitly stopped. Use an MCP session when the test requires additional app consent. An MCP server stops runners it started on session close or after ten idle minutes while idle and it finalizes its own recording and trace on closure. Call `phone_measure_stop` separately to finish a measurement before `phone_stop`.

If signing fails, check the team, device provisioning and private `build.log`. If the automation passcode prompt times out, check Settings → Developer → Enable UI Automation, then ask the holder to watch the device when restarting the helper. If the transport drops, stop the helper, reseat the cable and unlock the phone. On CoreDevice, open Xcode's Devices and Simulators window if the cable tunnel still fails to come up.

Run the no-device fixtures with `python3 -m unittest discover -s skills/alegre-phone/tests -v` from the stack checkout.
