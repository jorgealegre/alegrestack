"""Executable checks for the shared data comparison and bounded builds."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
COMPARE = ROOT / "skills/alegre-verify/scripts/compare-rows.py"
BUILD = ROOT / "skills/alegre-build/scripts/timed-build.py"


class Helpers(unittest.TestCase):
    def test_inventory_includes_nested_and_local_tools(self):
        with tempfile.TemporaryDirectory() as folder:
            repo = Path(folder)
            subprocess.run(["git", "init", "-q", repo], check=True)
            for name in ("Scripts/check.sh", ".githooks/pre-commit", ".agents/commands/team/nested/test.md",
                         "app/bin/helper", ".claude/hooks/ignored.sh"):
                path = repo / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.touch()
            (repo / ".gitignore").write_text(".claude/hooks/ignored.sh\n")
            (repo / "package.json").write_text('{"scripts":{"check":"hidden command value"}}')
            subprocess.run(["git", "-C", repo, "add", "package.json", "Scripts", ".githooks"], check=True)
            tool = ROOT / "skills/alegre-onboard/scripts/inventory.py"
            out = subprocess.check_output([sys.executable, tool, repo], text=True)
            for expected in ("Scripts/check.sh", ".githooks/pre-commit", ".agents/commands/team/nested/test.md",
                             "app/bin/helper", ".claude/hooks/ignored.sh", "package scripts: check"):
                self.assertIn(expected, out)
            self.assertNotIn("hidden command value", out)

    def test_rows(self):
        with tempfile.TemporaryDirectory() as folder:
            left = Path(folder) / "expected.json"
            right = Path(folder) / "actual.json"
            rows = [{"id": 1, "value": 2}, {"id": 2, "value": 3}]
            left.write_text(json.dumps({"items": rows}))
            cases = ((list(reversed(rows)), 0), (rows[1:], 1),
                     ([rows[0], {"id": 2, "value": 4}], 1), ([rows[0], rows[0]], 2))
            for observed, expected_status in cases:
                with self.subTest(observed=observed):
                    right.write_text(json.dumps({"items": observed}))
                    result = subprocess.run([sys.executable, COMPARE, left, right], capture_output=True)
                    self.assertEqual(result.returncode, expected_status, result.stderr)

    def test_build_owns_its_deadline(self):
        for seconds, code, status in [(10, "raise SystemExit(3)", 3),
                                      (0.1, "import time; time.sleep(4)", 124)]:
            with self.subTest(status=status):
                result = subprocess.run([sys.executable, BUILD, str(seconds), sys.executable, "-c", code],
                                        capture_output=True, timeout=12)
                self.assertEqual(result.returncode, status, result.stderr)
