#!/usr/bin/env python3
"""Discover project entry points and exercise explicitly selected verification tools."""

import argparse
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import urllib.request


SURFACES = {
    "web": ("index.html", "vite.config.*", "next.config.*", "astro.config.*", "playwright.config.*"),
    "ios": ("*.xcodeproj", "*.xcworkspace", "project.yml"),
    "android": ("AndroidManifest.xml", "settings.gradle", "settings.gradle.kts"),
}
PRUNE = {"node_modules", "build", "dist", "out", "vendor", "coverage", "DerivedData", "venv"}
RUNNERS = ("Makefile", "makefile", "justfile", "Justfile", "Taskfile.yml", "Taskfile.yaml",
           "gradlew", "Package.swift", "pyproject.toml", "Cargo.toml", "go.mod")
PLAYWRIGHT = ("playwright", "@playwright/test", "playwright-core")
PROBES = ("chrome", "playwright", "ios", "android", "phone")
PHONE_ADAPTER = Path(__file__).resolve().parents[2] / "alegre-phone/scripts/phone_mcp.py"


def read_package(path):
    try:
        with path.open("rb") as manifest:
            data = json.loads(manifest.read(256_000))
    except (OSError, UnicodeError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def project_inventory(root):
    signals = {name: [] for name in SURFACES}
    runners = []
    packages = []
    for index, (directory, subdirs, files) in enumerate(os.walk(root)):
        if index >= 200:
            break
        folder = Path(directory)
        relative = folder.relative_to(root)
        names = set(files)
        for surface, patterns in SURFACES.items():
            for pattern in patterns:
                matches = sorted(
                    name for name in names.union(subdirs) if Path(name).match(pattern)
                )
                signals[surface].extend(str(relative / name) for name in matches)
        subdirs[:] = sorted(
            name for name in subdirs
            if len(relative.parts) < 3 and not name.startswith(".") and name not in PRUNE
            and not name.endswith((".xcodeproj", ".xcworkspace"))
        )
        runners.extend(str(relative / name) for name in RUNNERS if name in names)
        if folder.name == "bin" and len(relative.parts) <= 2:
            runners.extend(str(relative / name) for name in sorted(names)
                           if os.access(folder / name, os.X_OK))
        if len(relative.parts) == 1 and folder.name == "scripts":
            runners.extend(str(relative / name) for name in sorted(names)
                           if os.access(folder / name, os.X_OK))
        if "package.json" not in names or (folder / "package.json").is_symlink():
            continue
        data = read_package(folder / "package.json")
        scripts = data.get("scripts")
        deps = set()
        for field in ("dependencies", "devDependencies", "optionalDependencies"):
            if isinstance(data.get(field), dict):
                deps.update(data[field])
        if deps.intersection(("vite", "next", "astro", "@sveltejs/kit", "@angular/core", *PLAYWRIGHT)):
            signals["web"].append(str(relative / "package.json"))
        if deps.intersection(("react-native", "expo", "@capacitor/core")):
            for surface in ("ios", "android"):
                signals[surface].append(str(relative / "package.json"))
        packages.append({"directory": str(relative),
                         "scripts": sorted(scripts) if isinstance(scripts, dict) else [],
                         "playwright": [name for name in PLAYWRIGHT if name in deps]})
    return {"surface_signals": signals, "runners": runners, "packages": packages,
            "scan_limit_reached": index >= 200}


def command_path(names, candidates=()):
    return next(filter(None, (shutil.which(name) for name in (*names, *candidates))), None)


def local_tools(phone_path):
    chrome = command_path(
        ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser"),
        ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",),
    )
    sdk_roots = [
        Path(os.environ[name]).expanduser() for name in ("ANDROID_HOME", "ANDROID_SDK_ROOT")
        if os.environ.get(name)
    ]
    sdk_roots.extend((Path.home() / "Library/Android/sdk", Path.home() / "Android/Sdk"))
    adb = command_path(("adb",), tuple(str(path / "platform-tools/adb") for path in sdk_roots))
    emulator = command_path(("emulator",), tuple(str(path / "emulator/emulator") for path in sdk_roots))
    return {
        "chrome": chrome, "node": shutil.which("node"), "xcrun": shutil.which("xcrun"),
        "adb": adb, "emulator": emulator, "phone": phone_path if phone_path and phone_path.is_file() else None,
    }


def stop_process(process):
    if os.name == "posix":
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    elif process.poll() is None:
        process.kill()
    process.communicate()


def run(command, *, cwd=None, timeout=12):
    process = subprocess.Popen(
        command, cwd=cwd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        start_new_session=os.name == "posix",
    )
    try:
        stdout, _ = process.communicate(timeout=timeout)
    except (subprocess.TimeoutExpired, KeyboardInterrupt):
        stop_process(process)
        raise
    if process.returncode:
        raise RuntimeError(f"command exited {process.returncode}")
    return stdout


def outcome(state, detail):
    return {"state": state, "detail": detail}


def probe_chrome(chrome):
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    marker = "data:text/html,AlegreStack-doctor"
    with tempfile.TemporaryDirectory(prefix="alegre-chrome-") as profile:
        process = subprocess.Popen(
            [chrome, "--headless", f"--user-data-dir={profile}", "--remote-debugging-port=0",
             "--remote-debugging-address=127.0.0.1", "--no-first-run", "--no-default-browser-check",
             "--disable-background-networking", marker],
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            start_new_session=os.name == "posix",
        )
        try:
            deadline = time.monotonic() + 12
            while time.monotonic() < deadline and process.poll() is None:
                try:
                    port = int((Path(profile) / "DevToolsActivePort").read_text().splitlines()[0])
                    with opener.open(f"http://127.0.0.1:{port}/json/list", timeout=1) as response:
                        targets = json.loads(response.read(128_000))
                    if any(target.get("url") == marker and target.get("webSocketDebuggerUrl")
                           for target in targets):
                        return outcome("tool-verified", "Isolated Chrome exposed the smoke page via DevTools.")
                except (OSError, ValueError, IndexError):
                    pass
                time.sleep(0.2)
        finally:
            stop_process(process)
    return outcome("blocked", "Could not reach isolated Chrome's DevTools endpoint.")


PLAYWRIGHT_SMOKE = """
(async () => {
  const [engine, ...names] = process.argv.slice(1);
  const name = names.find(candidate => {
    try { require.resolve(candidate); return true; } catch { return false; }
  });
  if (!name) { process.stdout.write('missing-module'); return; }
  const browser = await require(name)[engine].launch({ timeout: 10000 });
  try {
    const page = await browser.newPage();
    await page.goto('data:text/html,<button>Verify</button>');
    await page.getByRole('button', { name: 'Verify' }).click({ timeout: 5000 });
  } finally {
    await browser.close();
  }
  process.stdout.write('smoke-passed');
})().catch(() => { process.exitCode = 1; });
"""


def probe_playwright(node, root, packages, selected, engine):
    candidates = [item for item in packages if item["playwright"]
                  and (selected is None or item["directory"] == selected)]
    failures = []
    for item in candidates:
        directory = item["directory"]
        try:
            output = run([node, "-e", PLAYWRIGHT_SMOKE, engine, *item["playwright"]],
                         cwd=root / directory, timeout=20)
        except (OSError, RuntimeError, subprocess.TimeoutExpired):
            failures.append(directory)
            continue
        if output == b"smoke-passed":
            location = "the project root" if directory == "." else directory
            return outcome("tool-verified", f"Playwright {engine} opened a smoke page and clicked a button "
                           f"using the package in {location}.")
        if output != b"missing-module":
            failures.append(directory)
    if failures:
        return outcome("blocked", f"Could not exercise {engine} in {', '.join(failures)}. "
                       "Check the configured browser build and platform dependencies.")
    return outcome("blocked", "No installed Node Playwright dependency found in the selected package scope.")


def probe_ios(xcrun):
    run([xcrun, "--find", "simctl"])
    devices = json.loads(run([xcrun, "simctl", "list", "devices", "available", "--json"]))["devices"]
    applicable = [device for runtime, entries in devices.items() if ".iOS-" in runtime for device in entries]
    booted = sum(device.get("state") == "Booted" for device in applicable)
    if not applicable:
        return outcome("blocked", "CoreSimulator answered but has no available iOS simulator.")
    return outcome("reachable", f"CoreSimulator found {len(applicable)} available iOS simulator(s), {booted} booted.")


def probe_android(adb, emulator):
    if emulator:
        definitions = len(run([emulator, "-list-avds"]).splitlines())
    else:
        definitions = 0
    if not adb:
        return outcome("blocked", f"Found {definitions} AVD definition(s), but adb is unavailable.")
    devices = run([adb, "devices"]).decode("utf-8", errors="replace").splitlines()
    connected = sum(line.partition("\t")[2].strip() == "device" for line in devices)
    if not connected:
        return outcome("blocked", f"adb answered with no authorized device. Found {definitions} AVD definition(s).")
    return outcome("reachable", f"adb found {connected} authorized device(s). Found {definitions} AVD definition(s).")


def probe_phone(path):
    if path == PHONE_ADAPTER and not os.environ.get("PHONE_UDID", "").strip():
        return outcome("blocked", "Set PHONE_UDID to the approved wired device. See the Alegre Phone setup guide.")
    status = json.loads(run([sys.executable, str(path), "phone_status"], timeout=45))
    if not status.get("udid"):
        return outcome("blocked", "The adapter did not report a reachable physical device.")
    state = "running" if status.get("wda_running") else "idle"
    return outcome("reachable", f"The phone adapter reached a device. Its UI helper is {state}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, nargs="?", default=Path.cwd())
    parser.add_argument("--probe", action="append", choices=PROBES, default=[])
    parser.add_argument("--json", action="store_true", dest="json_output")
    parser.add_argument("--package-dir", help="Package directory relative to the project for the Playwright probe")
    parser.add_argument("--playwright-browser", choices=("chromium", "firefox", "webkit"), default="chromium")
    parser.add_argument("--phone-adapter", type=Path,
                        default=os.environ.get("ALEGRE_PHONE_ADAPTER", PHONE_ADAPTER),
                        help="Override the bundled adapter with a trusted local script")
    args = parser.parse_args()
    root = args.project.expanduser().resolve()
    if not root.is_dir():
        parser.error("project must be a directory")
    selected = None
    if args.package_dir is not None:
        package = (root / args.package_dir).resolve()
        if not package.is_relative_to(root):
            parser.error("--package-dir must be inside the project")
        selected = str(package.relative_to(root))
    phone = args.phone_adapter.expanduser().resolve() if args.phone_adapter else None
    inventory = project_inventory(root)
    packages = inventory["packages"]
    tools = local_tools(phone)
    detected = {
        "chrome": (tools["chrome"], "Chrome executable"),
        "playwright": (tools["node"] and any(item["playwright"] for item in packages),
                       "Node and a declared Playwright dependency"),
        "ios": (tools["xcrun"], "Xcode command-line launcher"),
        "android": (tools["adb"] or tools["emulator"], "adb or Android Emulator"),
        "phone": (tools["phone"], "Trusted local phone adapter"),
    }
    probes = {
        "chrome": lambda: probe_chrome(tools["chrome"]),
        "playwright": lambda: probe_playwright(tools["node"], root, packages, selected, args.playwright_browser),
        "ios": lambda: probe_ios(tools["xcrun"]),
        "android": lambda: probe_android(tools["adb"], tools["emulator"]),
        "phone": lambda: probe_phone(tools["phone"]),
    }
    results = {}
    for name, (available, label) in detected.items():
        if name not in args.probe:
            results[name] = outcome("detected" if available else "not-detected", label)
            continue
        if not available:
            results[name] = outcome("blocked", f"Missing {label}.")
            continue
        try:
            results[name] = probes[name]()
        except subprocess.TimeoutExpired:
            results[name] = outcome("blocked", "Probe timed out.")
        except (OSError, ValueError, RuntimeError, AttributeError, KeyError, TypeError):
            results[name] = outcome("blocked", f"Could not exercise {label}. Check local setup and permissions.")
    report = {"project": str(root), **inventory, "tools": results}
    if args.json_output:
        print(json.dumps(report, indent=2))
    else:
        print(f"Project {root}")
        for surface, evidence in inventory["surface_signals"].items():
            print(f"  {surface}: {', '.join(evidence) or 'no signals found'}")
        print("Project entry points")
        for runner in inventory["runners"]:
            print(f"  {runner}")
        for item in packages:
            print(f"  {item['directory']}/package.json scripts: {', '.join(item['scripts']) or 'none'}")
        if inventory["scan_limit_reached"]:
            print("  Inventory reached its directory limit. Read the project documentation for other entry points.")
        print("Verification tools")
        for name, result in results.items():
            print(f"  {name}: {result['state']} — {result['detail']}")
    return int(any(result["state"] == "blocked" for result in results.values()))


if __name__ == "__main__":
    raise SystemExit(main())
