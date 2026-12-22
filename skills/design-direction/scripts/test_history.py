#!/usr/bin/env python3

import base64
import json
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import zlib


SCRIPT = Path(__file__).resolve().with_name("history.py")
METADATA = {
    "flow": "Find an order", "state": "Results", "fixture": "fictional-orders-v1",
    "platform": "Safari", "viewport": "390x844 CSS px", "pose": "closed portrait",
    "theme": "light", "text_scale": "default", "source_revision": "local-first",
}


def write_png(path, width=4, height=5, gray=100, compressed=None):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    pixels = (b"\x00" + bytes([gray]) * width) * height
    path.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0))
        + chunk(b"IDAT", compressed or zlib.compress(pixels))
        + chunk(b"IEND", b"")
    )


class HistoryTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.project = self.root / "project"
        self.project.mkdir()
        self.evidence = self.root / "private-evidence"
        self.meta = self.root / "metadata.json"
        self.meta.write_text(json.dumps(METADATA))
        self.first = self.root / "first.png"
        self.candidate = self.root / "candidate.png"
        write_png(self.first)
        write_png(self.candidate, gray=200)

    def cli(self, *args, project=None, evidence=None, succeeds=True):
        result = subprocess.run(
            self.command(*args, project=project, evidence=evidence),
            text=True, capture_output=True, cwd=self.project,
        )
        self.assertEqual(result.returncode, 0 if succeeds else 2, result.stdout + result.stderr)
        return result.stdout if succeeds else result.stderr

    def command(self, *args, project=None, evidence=None):
        return [sys.executable, str(SCRIPT), "--project", str(project or self.project),
                "--evidence", str(evidence or self.evidence), *map(str, args)]

    def start(self):
        return self.cli("start", "first", self.first, "--metadata", self.meta)

    def compare(self, name, image=None, **kwargs):
        return self.cli("compare", name, image or self.candidate, "--metadata", self.meta,
                        "--task", "Where is the right order?", **kwargs)

    def decision(self, name, outcome, reason, **kwargs):
        return self.cli("decide", name, outcome, "--reason", reason, "--decided-by", "owner", "--source", "review 2", **kwargs)

    def record(self, name, filename="capture.json"):
        return json.loads((self.evidence / name / filename).read_text())

    def test_no_arguments_and_empty_status_are_read_only(self):
        result = subprocess.run([sys.executable, str(SCRIPT)], cwd=self.project,
                                text=True, capture_output=True, check=True)
        self.assertIn("usage:", result.stdout)
        self.assertEqual(self.cli("status"), "Baseline: (none)\n")
        self.assertFalse(self.evidence.exists())
        self.assertEqual(list(self.project.iterdir()), [])

    def test_first_and_explicit_outcomes(self):
        self.start()
        first = self.record("first")
        self.assertIsNone(first["baseline"])
        self.assertEqual(first["metadata"], METADATA)
        self.assertEqual((self.evidence / "first/screenshot.png").read_bytes(), self.first.read_bytes())
        self.assertEqual(self.cli("status"), "Baseline: first\nfirst: first capture\n")
        self.decision("first", "accept", "Observed state", succeeds=False)

        self.meta.write_text(json.dumps({**METADATA, "source_revision": "local-change"}))
        self.compare("rejected")
        pair = (self.evidence / "rejected/review.html").read_text()
        self.assertIn('id="imageA" src="data:image/png;base64,' + base64.b64encode(self.first.read_bytes()).decode(), pair)
        self.assertIn('id="imageB" src="data:image/png;base64,' + base64.b64encode(self.candidate.read_bytes()).decode(), pair)
        self.assertIn("rejected: pending", self.cli("status"))
        self.decision("rejected", "reject", "The title hides the order number")
        self.assertEqual(self.record("rejected", "decision.json")["reason"], "The title hides the order number")
        self.assertIn("Baseline: first", self.cli("status"))
        self.compare("revise")
        self.decision("revise", "revise", "Keep more space for the order number")
        self.assertIn("Baseline: first", self.cli("status"))
        self.compare("accepted")
        self.compare("stale")
        self.assertEqual(self.record("accepted")["baseline"], "first")
        self.decision("accepted", "accept", "  ", succeeds=False)
        self.decision("accepted", "accept", "The order number is easy to scan")
        self.assertEqual(self.record("accepted", "decision.json")["outcome"], "accept")
        self.assertEqual(self.record("accepted", "decision.json")["source"], "review 2")
        self.assertIn("Baseline: accepted", self.cli("status"))
        self.decision("stale", "accept", "An old review", succeeds=False)
        self.compare("next", self.first)
        self.assertEqual(self.record("next")["baseline"], "accepted")
        self.assertTrue((self.evidence / "rejected/review.html").is_file())
        self.assertEqual(self.record("first"), first)

    def test_incompatible_or_unsafe_input_does_not_create_capture(self):
        self.start()
        for field in METADATA.keys() - {"source_revision"}:
            with self.subTest(field=field):
                self.meta.write_text(json.dumps({**METADATA, field: "different"}))
                self.assertIn(field, self.compare("mismatch", succeeds=False))
        self.meta.write_text(json.dumps(METADATA))
        write_png(self.candidate, width=6)
        self.assertIn("pixel dimensions", self.compare("different-size", succeeds=False))
        self.candidate.write_bytes(self.candidate.read_bytes()[:-1])
        self.compare("truncated", succeeds=False)
        self.candidate.unlink()
        self.candidate.symlink_to(self.first)
        self.compare("symlink", succeeds=False)
        self.assertEqual([entry.name for entry in self.evidence.iterdir() if not entry.name.startswith(".")], ["first"])

    def test_reject_bad_pixels_before_archiving(self):
        write_png(self.candidate, compressed=b"invalid stream")
        self.cli("start", "bad", self.candidate, "--metadata", self.meta, succeeds=False)
        self.assertFalse((self.evidence/".design-history").exists())
        self.start()
        self.compare("broken", succeeds=False)
        write_png(self.candidate, compressed=zlib.compress(b"short"))
        self.compare("short", succeeds=False)
        self.assertIn("Baseline: first", self.cli("status"))

    def test_decisions_and_reuse_check_archived_bytes(self):
        self.start()
        self.compare("second")
        review = self.evidence / "second/review.html"
        content = review.read_bytes()
        review.unlink()
        self.decision("second", "accept", "Not there", succeeds=False)
        review.write_bytes(content)
        screenshot = self.evidence / "second/screenshot.png"
        screenshot.write_bytes(self.first.read_bytes())
        self.decision("second", "accept", "Wrong image", succeeds=False)
        screenshot.write_bytes(self.candidate.read_bytes())
        self.decision("second", "accept", "Verified")
        screenshot.write_bytes(self.first.read_bytes())
        self.compare("third", succeeds=False)
        self.assertFalse((self.evidence / "third").exists())

    def test_no_nested_history(self):
        self.start()
        for where in (self.evidence/"phone", self.evidence/"first"/"phone"):
            self.cli("start", "new", self.first, "--metadata", self.meta, evidence=where, succeeds=False)
            self.assertFalse(where.exists())
        self.assertIn("Baseline: first", self.cli("status"))

    def test_require_decider(self):
        self.start()
        self.compare("second")
        self.cli("decide", "second", "accept", "--reason", "Yes", succeeds=False)
        self.assertIn("second: pending", self.cli("status"))

    def test_no_overwrite_or_cross_project_use(self):
        self.start()
        self.compare("first", succeeds=False)
        self.compare("candidate")
        self.decision("candidate", "reject", "Original reason")
        self.decision("candidate", "accept", "Replacement reason", succeeds=False)
        self.assertEqual(self.record("candidate", "decision.json")["reason"], "Original reason")
        self.cli("start", "again", self.first, "--metadata", self.meta, succeeds=False)
        other = self.root / "other-project"
        other.mkdir()
        self.cli("status", project=other, succeeds=False)
        alias = self.root / "alias"
        alias.symlink_to(self.project, target_is_directory=True)
        self.cli("start", "first", self.first, "--metadata", self.meta,
                 evidence=alias / "evidence", succeeds=False)
        self.assertEqual(list(self.project.iterdir()), [])
        self.assertFalse((self.evidence / "again").exists())

    def test_linked_worktree_uses_shared_project(self):
        subprocess.run(["git", "init", "-q", str(self.project)], check=True)
        checkout = self.root / "worktree"
        checkout.mkdir()
        linked_git = self.project / ".git/worktrees/worktree"
        linked_git.mkdir(parents=True)
        (linked_git / "commondir").write_text("../..\n")
        (linked_git / "HEAD").write_text("ref: refs/heads/test\n")
        (linked_git / "gitdir").write_text(f"{checkout / '.git'}\n")
        (checkout / ".git").write_text(f"gitdir: {linked_git}\n")
        self.start()
        self.assertIn("Baseline: first", self.cli("status", project=checkout))
        self.compare("candidate", project=checkout)
        self.assertEqual(self.record("candidate")["project"], str(self.project.resolve()))
        for root in (checkout, self.project):
            self.cli("start", "another", self.first, "--metadata", self.meta, project=checkout,
                     evidence=root / "local-evidence", succeeds=False)
            self.assertFalse((root / "local-evidence").exists())

    def test_concurrent_acceptance_can_only_advance_once(self):
        self.start()
        self.compare("left")
        self.compare("right")
        names = ("left", "right")
        processes = [
            subprocess.Popen(self.command("decide", name, "accept", "--reason", "Reviewed", "--decided-by", "owner", "--source", "review 3"),
                             text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            for name in names
        ]
        for process in processes:
            process.communicate(timeout=10)
        self.assertCountEqual([process.returncode for process in processes], [0, 2])
        accepted = [name for name, process in zip(names, processes) if process.returncode == 0]
        self.assertIn(f"Baseline: {accepted[0]}", self.cli("status"))
        self.assertEqual([name for name in names if (self.evidence / name / "decision.json").exists()],
                         accepted)


if __name__ == "__main__":
    unittest.main()
