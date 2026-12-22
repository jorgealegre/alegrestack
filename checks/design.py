"""Run the design skills' own tests. The browser ones need PLAYWRIGHT_ROOT, a project with Playwright and Chromium."""
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
import sys

skills = Path(__file__).resolve().parents[1] / "skills"
direction, review = skills / "design-direction/scripts", skills / "design-review/scripts"
runs = [[sys.executable, direction / name] for name in
        ("test_coverage.py", "test_library.py", "test_history.py", "test_studio.py")]
runs.append([sys.executable, direction / "library.py", "verify"])
if os.environ.get("PLAYWRIGHT_ROOT"):
    runs += [["node", path] for path in (direction / "test-pair.mjs", review / "test.mjs",
                                         review / "test-journey.mjs", review / "test-reversal.mjs")]
else:
    print("PLAYWRIGHT_ROOT is not set: the four browser tests did not run.")


def run(command):
    return command[1], subprocess.run([str(part) for part in command], capture_output=True, text=True)


failed = 0
with ThreadPoolExecutor() as pool:
    for script, result in pool.map(run, runs):
        print(f"{'ok' if result.returncode == 0 else 'FAILED'} {script.relative_to(skills)}")
        if result.returncode:
            failed += 1
            print(result.stdout + result.stderr)
sys.exit(1 if failed else 0)
