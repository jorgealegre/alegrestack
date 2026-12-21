#!/usr/bin/env python3
"""Drive a selected Android emulator for local app verification."""

import argparse
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import tempfile
import time
import uuid
from xml.etree import ElementTree

from video_frames import extract_frames, positive, prepare_capture


class Emulator:
    def __init__(self, args):
        self.args = args
        self.env = os.environ.copy()
        if args.sdk:
            sdk = str(args.sdk.resolve())
            self.env.update(ANDROID_HOME=sdk, ANDROID_SDK_ROOT=sdk)
            self.env["PATH"] = os.pathsep.join((
                f"{sdk}/platform-tools", f"{sdk}/emulator", self.env.get("PATH", "")
            ))
        self.adb = self.tool("adb")
        self.serial = args.serial

    def tool(self, name):
        path = shutil.which(name, path=self.env.get("PATH"))
        if not path:
            raise ValueError(f"{name} must be on PATH or in the selected Android SDK")
        return path

    def execute(self, command, **kwargs):
        return subprocess.run(command, env=self.env, check=True, **kwargs)

    def command(self, *args, **kwargs):
        return self.execute([self.adb, "-s", self.serial, *args], **kwargs)

    def read(self, *args):
        return self.command(*args, capture_output=True, text=True).stdout.strip()

    def shell(self, *args, **kwargs):
        return self.command("shell", shlex.join(args), **kwargs)

    def read_shell(self, *args):
        return self.read("shell", shlex.join(args))

    def matching(self):
        result = self.execute([self.adb, "devices"], capture_output=True, text=True).stdout
        matches = []
        for line in result.splitlines():
            columns = line.split()
            if len(columns) < 2 or columns[1] != "device":
                continue
            serial = columns[0]
            if not re.fullmatch(r"emulator-\d+", serial) or (self.serial and serial != self.serial):
                continue
            check = subprocess.run(
                [self.adb, "-s", serial, "shell", "getprop ro.boot.qemu.avd_name"],
                env=self.env, capture_output=True, text=True,
            )
            if check.returncode == 0 and check.stdout.strip() == self.args.avd:
                matches.append(serial)
        return matches

    def resolve(self):
        matches = self.matching()
        if self.serial:
            if self.serial not in matches:
                raise ValueError(f"{self.serial} is not a ready emulator for AVD {self.args.avd}")
            return
        if not matches:
            raise ValueError(f"no ready emulator for AVD {self.args.avd}")
        if len(matches) > 1:
            raise ValueError(f"several emulators match AVD {self.args.avd}; set --serial: {', '.join(matches)}")
        self.serial = matches[0]

    def wake(self):
        self.shell("input", "keyevent", "KEYCODE_WAKEUP", stdout=subprocess.DEVNULL)

    def boot(self):
        matches = self.matching()
        launched = None
        if self.serial:
            if self.serial not in matches:
                raise ValueError("the selected serial is unavailable; omit --serial to start a new emulator")
        elif len(matches) == 1:
            self.serial = matches[0]
        elif matches:
            raise ValueError(f"several emulators match AVD {self.args.avd}; set --serial")
        else:
            command = [self.tool("emulator"), "-avd", self.args.avd, "-no-audio", "-no-boot-anim"]
            if not self.args.window:
                command.append("-no-window")
            with tempfile.NamedTemporaryFile(prefix="alegre-emulator-", suffix=".log", delete=False) as log:
                launched = subprocess.Popen(
                    command, env=self.env, stdin=subprocess.DEVNULL, stdout=log,
                    stderr=subprocess.STDOUT, start_new_session=True,
                )
                print(f"emulator starting; log: {log.name}", flush=True)

        deadline = time.monotonic() + self.args.timeout
        while time.monotonic() < deadline:
            if launched and launched.poll() is not None:
                raise ValueError(f"emulator exited during startup (exit {launched.returncode})")
            if not self.serial:
                matches = self.matching()
                if len(matches) > 1:
                    raise ValueError(f"several emulators match AVD {self.args.avd}; set --serial")
                if matches:
                    self.serial = matches[0]
            if self.serial and self.read_shell("getprop", "sys.boot_completed") == "1":
                self.wake()
                self.shell("wm", "dismiss-keyguard")
                self.status()
                return
            time.sleep(1)
        raise ValueError(f"AVD did not boot within {self.args.timeout:g} seconds")

    def status(self):
        version = self.read_shell("getprop", "ro.build.version.release")
        api = self.read_shell("getprop", "ro.build.version.sdk")
        print(f"{self.serial} ({self.args.avd}, Android {version}, API {api})")

    def stop(self):
        self.command("emu", "kill")

    def snapshot(self):
        if not re.fullmatch(r"[A-Za-z0-9_.-]+", self.args.name):
            raise ValueError("snapshot name must use letters, digits, dots, underscores, or dashes")
        output = self.read("emu", "avd", "snapshot", "save", self.args.name)
        if "KO:" in output:
            raise ValueError(output)
        print(output)

    def appearance(self):
        self.shell("cmd", "uimode", "night", {"dark": "yes", "light": "no"}[self.args.mode])
        print(self.read_shell("cmd", "uimode", "night"))

    def fontscale(self):
        self.shell("settings", "put", "system", "font_scale", str(self.args.scale))
        print(self.read_shell("settings", "get", "system", "font_scale"))

    def locale(self):
        languages = "" if self.args.language == "system" else self.args.language
        if not self.read_shell("pm", "path", self.args.package).startswith("package:"):
            raise ValueError(f"package is not installed: {self.args.package}")
        self.shell(
            "cmd", "locale", "set-app-locales", self.args.package, "--user", "current", "--locales", languages
        )
        print(self.read_shell("cmd", "locale", "get-app-locales", self.args.package, "--user", "current"))

    def run(self):
        if self.args.gradle_task:
            if not self.args.project:
                raise ValueError("--gradle-task requires --project")
            project = self.args.project.resolve()
            self.execute([str(project / "gradlew"), *self.args.gradle_task], cwd=project)
        apk = self.args.apk.resolve()
        if not apk.is_file():
            raise ValueError(f"APK not found: {apk}")
        self.wake()
        self.command("install", "-r", str(apk))
        self.shell("am", "force-stop", self.args.package)
        launch = self.read_shell("am", "start", "-W", "-n", f"{self.args.package}/{self.args.activity}")
        print(launch)
        if re.search(r"^\s*(Error|Exception)", launch, re.MULTILINE):
            raise ValueError("Android did not launch the requested activity")

    def shot(self):
        self.wake()
        output = self.args.output.resolve()
        output.parent.mkdir(parents=True, exist_ok=True)
        screenshot = self.command("exec-out", "screencap", "-p", capture_output=True).stdout
        if not screenshot.startswith(b"\x89PNG\r\n\x1a\n"):
            raise ValueError("adb did not return a PNG screenshot")
        with output.open("xb") as file:
            file.write(screenshot)
        print(output)
        if self.args.package:
            night = self.read_shell("cmd", "uimode", "night")
            scale = self.read_shell("settings", "get", "system", "font_scale")
            language = self.read_shell(
                "cmd", "locale", "get-app-locales", self.args.package, "--user", "current"
            )
            print(f"{night}, font scale: {scale}, {language}")

    def layout(self):
        self.wake()
        xml = self.read("exec-out", "uiautomator", "dump", "/dev/tty")
        start = xml.find("<hierarchy")
        stop = xml.find("</hierarchy>", start)
        if start == -1 or stop == -1:
            raise ValueError("uiautomator did not return a view hierarchy")
        pattern = re.compile(self.args.pattern) if self.args.pattern else None
        hierarchy = ElementTree.fromstring(xml[start:stop + len("</hierarchy>")])
        matches = []
        for node in hierarchy.iter("node"):
            line = "  ".join(
                f"{name}={node.get(name, '')}"
                for name in ("text", "content-desc", "resource-id", "bounds")
            )
            if pattern is None or pattern.search(line):
                matches.append(line)
        if not matches:
            raise ValueError("no hierarchy nodes matched")
        print("\n".join(matches))

    def capture(self):
        if not shutil.which("ffprobe"):
            raise ValueError("ffprobe must be on PATH")
        video = prepare_capture(self.args.output)
        remote = f"/data/local/tmp/alegre-capture-{uuid.uuid4().hex}.mp4"
        options = ["--time-limit", str(self.args.seconds)]
        if self.args.size:
            options.extend(("--size", self.args.size))
        self.wake()
        try:
            self.shell("screenrecord", *options, remote)
            self.command("pull", remote, str(video.resolve()))
        finally:
            self.shell("rm", "-f", remote)
        extract_frames(video, self.args.fps)
        duration = subprocess.check_output([
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=nw=1:nk=1", str(video.resolve()),
        ], text=True).strip()
        print(f"recorded {duration}s (requested {self.args.seconds}s)")


def bounded_seconds(value):
    try:
        seconds = int(value)
    except ValueError:
        seconds = 0
    if not 1 <= seconds <= 180:
        raise argparse.ArgumentTypeError("screenrecord requires an integer number of seconds from 1 to 180")
    return seconds


def video_size(value):
    if not re.fullmatch(r"[1-9][0-9]*x[1-9][0-9]*", value):
        raise argparse.ArgumentTypeError("expected WIDTHxHEIGHT")
    return value


def locale_name(value):
    if not re.fullmatch(r"system|[A-Za-z0-9-]+(?:,[A-Za-z0-9-]+)*", value):
        raise argparse.ArgumentTypeError("expected system or comma-separated language tags")
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--avd", required=True, help="exact Android Virtual Device name")
    parser.add_argument("--serial", default=os.environ.get("ANDROID_SERIAL"), help="exact emulator serial")
    sdk = os.environ.get("ANDROID_HOME") or os.environ.get("ANDROID_SDK_ROOT")
    parser.add_argument("--sdk", type=Path, default=sdk, help="Android SDK root (or use PATH)")
    commands = parser.add_subparsers(dest="action", required=True)
    boot = commands.add_parser("boot", help="launch the AVD or wait for it to boot")
    boot.add_argument("--window", action="store_true")
    boot.add_argument("--timeout", type=positive, default=120.0)
    commands.add_parser("status", help="show the selected emulator and its Android version")
    commands.add_parser("stop", help="stop only the selected emulator")
    commands.add_parser("snapshot", help="save a snapshot of the selected emulator").add_argument("name")
    commands.add_parser("appearance", help="set light or dark mode").add_argument("mode", choices=("light", "dark"))
    commands.add_parser("fontscale", help="set the system font scale").add_argument("scale", type=positive)
    locale = commands.add_parser("locale", help="set per-app language on Android 13 or later")
    locale.add_argument("package")
    locale.add_argument("language", type=locale_name, help="system or comma-separated language tags")
    run = commands.add_parser("run", help="install the chosen APK and cold-start its activity")
    run.add_argument("--apk", required=True, type=Path)
    run.add_argument("--package", required=True)
    run.add_argument("--activity", required=True)
    run.add_argument("--project", type=Path, help="root containing the project's Gradle wrapper")
    run.add_argument("--gradle-task", action="append", help="optional wrapper task, repeatable")
    shot = commands.add_parser("shot", help="save a PNG screenshot")
    shot.add_argument("output", type=Path)
    shot.add_argument("--package", help="also record appearance, font scale, and the app locale (API 33+)")
    commands.add_parser("layout", help="inspect the active screen's UI hierarchy").add_argument("pattern", nargs="?")
    capture = commands.add_parser("capture", help="record video and extract frames plus a contact sheet")
    capture.add_argument("seconds", type=bounded_seconds)
    capture.add_argument("output", type=Path)
    capture.add_argument("--fps", type=positive, default=10.0)
    capture.add_argument("--size", type=video_size, help="encoder width and height in the active orientation")
    args = parser.parse_args()

    try:
        emulator = Emulator(args)
        if args.action != "boot":
            emulator.resolve()
        getattr(emulator, args.action)()
    except (OSError, ValueError, subprocess.SubprocessError, re.error, ElementTree.ParseError) as error:
        parser.exit(1, f"android-drive: {error}\n")
    except KeyboardInterrupt:
        parser.exit(130, "android-drive interrupted\n")


if __name__ == "__main__":
    main()
