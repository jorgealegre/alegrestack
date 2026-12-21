# Set up the Mac

1. Install full Xcode and sign in under Settings → Accounts with the intended Apple Development team. Connect the approved iPhone by cable, trust the Mac, enable Developer Mode, and enable UI Automation in Settings → Developer. Get its hardware UDID from Xcode → Window → Devices and Simulators. [Apple Developer Mode guide](https://developer.apple.com/documentation/xcode/enabling-developer-mode-on-a-device) · [Xcode command-line tools](https://developer.apple.com/documentation/xcode/xcode-command-line-tool-reference)
2. Install `libimobiledevice` and `libusbmuxd` if using the USB multiplexer, and `ffmpeg` if recording video. Use the CoreDevice cable tunnel on Macs where usbmuxd does not enumerate the phone. [libimobiledevice](https://formulae.brew.sh/formula/libimobiledevice) · [libusbmuxd](https://formulae.brew.sh/formula/libusbmuxd) · [FFmpeg](https://formulae.brew.sh/formula/ffmpeg)
3. With the device holder's approval, build WebDriverAgent using the selected team and a runner bundle ID controlled by that team. Xcode can create the necessary development provisioning resources. Run the following with the three local shell variables populated and `PHONE_SKILL` set to the absolute path of this skill.

   ```sh
   PHONE_UDID="$DEVICE_UDID" PHONE_USE_TEAM="$APPLE_DEVELOPMENT_TEAM" \
     PHONE_USE_BUNDLE="$RUNNER_BUNDLE_ID" sh "$PHONE_SKILL/scripts/setup.sh"
   ```

   The kit checks that the selected phone is wired, fetches the pinned WebDriverAgent, applies both patches, and builds into a private state directory. Rebuild if a change to Xcode, iOS or signing leaves the runner incompatible. Logs and captures default to `~/.local/share/alegre-phone`. To override that anywhere, set the same absolute `PHONE_USE_STATE` in setup and the MCP host.

## Set project scope

Use the project's `ALEGRESTACK.md` or linked verification guide to record the test build and install command, test app bundle ID, display name for system alerts, approved device selection, and the exact test URL for a web flow. This is project documentation. Keep the actual device UDID, local paths and development team credentials in local configuration.

Register a local stdio MCP server anchored to this project's pinned skill. Set the launch program to `python3`, its argument to the absolute `scripts/phone_mcp.py` path, and its environment as follows.

| Variable | Value |
| --- | --- |
| `PHONE_UDID` | The approved wired iPhone's hardware UDID. Use the same device selected in setup. |
| `PHONE_USE_TEST_APP` | One exact test app bundle ID. On mobile web, this can be the approved browser used for testing. |
| `PHONE_USE_TEST_APP_NAME` | Optional app display name shown by iOS in permission prompts. |
| `PHONE_USE_TRANSPORT` | Optional `auto` (default), `usbmux` or `tunnel`. |
| `PHONE_USE_STATE` | Optional absolute private state directory. Share it across sessions using the same phone so they use one lock. |

For Claude, use the local project scope with the variables already set:

```sh
claude mcp add --scope local alegre-phone -e "PHONE_UDID=$DEVICE_UDID" \
  -e "PHONE_USE_TEST_APP=$TEST_APP_BUNDLE_ID" -e "PHONE_USE_TEST_APP_NAME=$TEST_APP_NAME" \
  -- python3 "$PHONE_SKILL/scripts/phone_mcp.py"
```

For Codex, Cursor or another host, configure this stdio program in the trusted project scope using local environment values. If a host supports only a user-wide registration, keep each project’s test bindings under a distinct server name and select the one named in ALEGRESTACK.md. Confirm the resulting scope with `phone_status` before starting the helper.

## Source and license

The stdio adapter, patches and fixture tests were adapted from Jorge's earlier private phone-use skill. The setup fetches and patches [Appium WebDriverAgent v16.14.0 at the pinned revision](https://github.com/appium/WebDriverAgent/tree/d17782422d55ff1e5e0ceb74eb1fd509cc0c35b6). The WDA patches carry the upstream [BSD 3-Clause license and notice](../scripts/WebDriverAgent.LICENSE).
