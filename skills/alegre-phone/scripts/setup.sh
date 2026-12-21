#!/bin/sh
# Fetch, patch and build Appium WebDriverAgent for the approved USB-connected iPhone.
set -eu
umask 077
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
STATE=${PHONE_USE_STATE:-"$HOME/.local/share/alegre-phone"}
WDA_COMMIT=d17782422d55ff1e5e0ceb74eb1fd509cc0c35b6

: "${PHONE_UDID:?Set the approved iPhone's hardware UDID from Xcode}"
: "${PHONE_USE_TEAM:?Set your Apple Development team ID}"
: "${PHONE_USE_BUNDLE:?Set the WebDriverAgent runner's signing bundle ID}"

xcodebuild -version >/dev/null
python3 "$HERE/phone_mcp.py" --check-device

mkdir -p "$STATE"
chmod 700 "$STATE"
STATE=$(CDPATH= cd -- "$STATE" && pwd)
if [ ! -d "$STATE/WebDriverAgent" ]; then
  git clone --filter=blob:none --no-checkout https://github.com/appium/WebDriverAgent.git "$STATE/WebDriverAgent"
fi
cd "$STATE/WebDriverAgent"
git checkout -q --detach "$WDA_COMMIT"
rm -f "$STATE/build-device"

# Keep the video socket on the same interface as WDA and leave iOS keyboard preferences alone.
for patch in "$HERE/0001-mjpeg-honor-use-ip.patch" "$HERE/0002-keep-keyboard-preferences.patch"; do
  if git apply --check "$patch" 2>/dev/null; then
    git apply "$patch"
  elif ! git apply --reverse --check "$patch" 2>/dev/null; then
    printf '%s\n' "Could not apply $(basename "$patch"). Rebuild from a clean WebDriverAgent checkout." >&2
    exit 1
  fi
done

if ! xcodebuild -project WebDriverAgent.xcodeproj -scheme WebDriverAgentRunner \
  -destination "id=$PHONE_UDID" -derivedDataPath DerivedData -allowProvisioningUpdates \
  DEVELOPMENT_TEAM="$PHONE_USE_TEAM" CODE_SIGN_STYLE=Automatic "CODE_SIGN_IDENTITY=Apple Development" \
  PRODUCT_BUNDLE_IDENTIFIER="$PHONE_USE_BUNDLE" build-for-testing >"$STATE/build.log" 2>&1; then
  printf '%s\n' "WebDriverAgent build failed. Inspect the private log at $STATE/build.log." >&2
  exit 1
fi

for run in DerivedData/Build/Products/*.xctestrun Build/Products/*.xctestrun; do
  if [ -f "$run" ]; then
    printf '%s\n' "$PHONE_UDID" >"$STATE/build-device"
    printf '%s\n' "WebDriverAgent built. Use the same PHONE_UDID and PHONE_USE_STATE in your agent host."
    exit 0
  fi
done
printf '%s\n' "Xcode did not produce an .xctestrun file. Inspect $STATE/build.log." >&2
exit 1
