import json
from pathlib import Path
import subprocess
import tempfile
import unittest


SCRIPT = Path(__file__).with_name("coverage.py")


class CoverageTest(unittest.TestCase):
    def run_cli(self, sample, field="pay", state="state"):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "private-source-name.json"
            path.write_bytes(sample)
            command = [str(SCRIPT), str(path), "--key", "key", "--field", field]
            if state:
                command.extend(["--state", state])
            return subprocess.run(command, capture_output=True, text=True, check=False)

    def test_pay_presence_comparability_and_conflicting_duplicates(self):
        comparable_zero = {"key": "private-a", "pay": 0, "state": "comparable"}
        sample = [
            comparable_zero,
            dict(comparable_zero, pay=0.0),
            {"key": "private-b", "pay": None},
            {"key": "private-c", "pay": 600, "state": "not_comparable"},
            {"key": "private-d", "pay": 900},
            {"key": "private-e"},
            {"key": "private-f", "pay": 650, "state": "comparable"},
            {"key": "private-f", "pay": 650, "state": "not_comparable"},
            {"key": "private-g", "pay": False},
            {"key": "private-g", "pay": 0},
        ]
        for records in (sample, list(reversed(sample))):
            result = self.run_cli(json.dumps(records).encode())
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(
                json.loads(result.stdout),
                {
                    "rows": 10,
                    "unique_records": 7,
                    "duplicate_rows": 3,
                    "conflicting_records": 2,
                    "presence": {"present": 3, "missing": 2},
                    "comparability": {"comparable": 1, "not_comparable": 1, "unknown": 3},
                },
            )
            self.assertEqual(result.stderr, "")

    def test_inventory_without_comparability(self):
        result = self.run_cli(
            b'[{"key":"a","stock":0},{"key":"b"},{"key":"b","stock":null}]',
            field="stock",
            state=None,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            json.loads(result.stdout),
            {
                "rows": 3,
                "unique_records": 2,
                "duplicate_rows": 1,
                "conflicting_records": 0,
                "presence": {"present": 1, "missing": 1},
            },
        )

    def test_empty_cohort_has_zero_counts(self):
        result = self.run_cli(b"[]")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["unique_records"], 0)

    def test_bad_samples_have_no_partial_output_or_record_details(self):
        samples = [
            b'[{"key":"secret-value"}',
            b'[{"key":"secret-value","key":"duplicate"}]',
            b'{"key":"secret-value"}',
            b'["secret-value"]',
            b'[{"key":null,"pay":"secret-value"}]',
            b'[{"key":" ","pay":"secret-value"}]',
            b'[{"key":"secret-value","pay":NaN}]',
            b'[{"key":"secret-value","pay":null,"state":"comparable"}]',
            b'[{"key":"secret-value","pay":10,"state":["secret-value"]}]',
            b'[{"key":"secret-value","pay":["secret-value"]}]',
            b'\xffsecret-value',
            b" " * (5 * 1024 * 1024) + b"secret-value",
        ]
        for index, sample in enumerate(samples):
            with self.subTest(index=index):
                result = self.run_cli(sample)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, "")
                self.assertTrue(result.stderr.startswith("coverage: "))
                self.assertNotIn("secret-value", result.stderr)
                self.assertNotIn("private-source-name", result.stderr)
                self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
