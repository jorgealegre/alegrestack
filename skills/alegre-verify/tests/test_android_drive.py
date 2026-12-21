"""Device-free CLI checks. Run with Python's unittest discovery."""

import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import textwrap
import unittest


DRIVER = Path(__file__).resolve().parents[1] / "scripts" / "android-drive.py"
ADB_FIXTURE = """\
    import json
    import os
    import sys

    args = sys.argv[1:]
    with open(os.environ["ALEGRE_TEST_COMMANDS"], "a", encoding="utf-8") as log:
        log.write(json.dumps(args) + "\\n")

    if args == ["devices"]:
        print("List of devices attached")
        print("physical-phone\\tdevice")
        print("emulator-5554\\tdevice")
        print("emulator-5556\\tdevice")
    elif args[2:] == ["shell", "getprop ro.boot.qemu.avd_name"]:
        print("Fixture")
    elif args[1] == "emulator-5556":
        if args[2:] == ["emu", "kill"]:
            print("OK")
        elif args[2:] == ["shell", "input keyevent KEYCODE_WAKEUP"]:
            pass
        elif args[3].startswith("screenrecord "):
            sys.exit(7)
        elif not args[3].startswith("rm -f "):
            sys.exit(9)
    else:
        sys.exit(9)
"""


class AndroidDriveTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="alegre-android-test-")
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        tools = self.root / "platform-tools"
        tools.mkdir()
        fixture = self.root / "adb_fixture.py"
        fixture.write_text(textwrap.dedent(ADB_FIXTURE), encoding="utf-8")
        adb = tools / "adb"
        adb.write_text(
            f'#!/bin/sh\nexec {shlex.quote(sys.executable)} {shlex.quote(str(fixture))} "$@"\n',
            encoding="utf-8",
        )
        adb.chmod(0o755)
        for name in ("ffmpeg", "ffprobe"):
            stub = tools / name
            stub.write_text("#!/bin/sh\nexit 99\n", encoding="utf-8")
            stub.chmod(0o755)
        self.log = self.root / "commands.jsonl"
        self.env = dict(
            os.environ,
            PATH=os.pathsep.join((str(tools), os.environ.get("PATH", ""))),
            ALEGRE_TEST_COMMANDS=str(self.log),
            PYTHONDONTWRITEBYTECODE="1",
        )
        self.env.pop("ANDROID_SERIAL", None)

    def drive(self, *args):
        return subprocess.run(
            [sys.executable, DRIVER, "--sdk", self.root, "--avd", "Fixture", *args],
            env=self.env, capture_output=True, text=True,
        )

    def commands(self):
        return [json.loads(line) for line in self.log.read_text(encoding="utf-8").splitlines()]

    def test_stop_requires_a_unique_emulator_or_exact_serial(self):
        ambiguous = self.drive("stop")
        self.assertEqual(ambiguous.returncode, 1)
        self.assertIn("several emulators", ambiguous.stderr)
        physical = self.drive("--serial", "physical-phone", "stop")
        self.assertEqual(physical.returncode, 1)
        selected = self.drive("--serial", "emulator-5556", "stop")
        self.assertEqual(selected.returncode, 0, selected.stderr)
        stops = [command for command in self.commands() if command[2:] == ["emu", "kill"]]
        self.assertEqual(stops, [["-s", "emulator-5556", "emu", "kill"]])

    def test_recording_failure_cleans_up_only_its_temporary_file(self):
        capture = self.drive("--serial", "emulator-5556", "capture", "5", str(self.root / "evidence"))
        self.assertEqual(capture.returncode, 1)
        self.assertIn("returned non-zero exit status 7", capture.stderr)
        commands = [shlex.split(command[3]) for command in self.commands() if len(command) == 4]
        remote = next(command[-1] for command in commands if command[0] == "screenrecord")
        self.assertTrue(remote.startswith("/data/local/tmp/alegre-capture-"))
        self.assertIn(["rm", "-f", remote], commands)
        self.assertFalse((self.root / "evidence" / "capture.mp4").exists())


if __name__ == "__main__":
    unittest.main()
