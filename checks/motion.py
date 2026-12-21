"""Exercise the optional motion tool on synthetic images without a simulator."""
import csv
from pathlib import Path
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

script = Path(__file__).resolve().parents[1] / "skills/alegre-verify/scripts/motion-metrics.py"
with tempfile.TemporaryDirectory() as folder:
    frames = Path(folder)
    for index, left in enumerate((None, 1, 12)):
        frame = Image.new("RGB", (24, 24), "black")
        if left is not None:
            ImageDraw.Draw(frame).rectangle((left, 4, left + 3, 10), fill="white")
        frame.save(frames / f"{index:02d}.png")
    output = frames / "results"
    subprocess.run([sys.executable, script, frames, "--region", "0,0,24,24", "--out", output], check=True)
    with (output / "metrics.csv").open() as data:
        rows = list(csv.DictReader(data))
    assert len(rows) == 3 and "snap" in rows[-1]["flags"], rows
