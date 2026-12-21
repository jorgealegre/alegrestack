"""Shared artifact handling for simulator and emulator captures."""

import argparse
import math
import shutil
import subprocess


def positive(value):
    try:
        number = float(value)
    except ValueError:
        raise argparse.ArgumentTypeError("expected a positive number") from None
    if not math.isfinite(number) or number <= 0:
        raise argparse.ArgumentTypeError("expected a positive number")
    return number


def prepare_capture(output):
    if not shutil.which("ffmpeg"):
        raise ValueError("ffmpeg must be on PATH")
    if output.exists() and any(output.iterdir()):
        raise ValueError(f"capture directory must be empty: {output}")
    (output / "frames").mkdir(parents=True)
    return output / "capture.mp4"


def extract_frames(video, fps):
    if not video.is_file() or video.stat().st_size == 0:
        raise ValueError(f"recording is empty: {video}")

    output = video.parent
    ffmpeg = ["ffmpeg", "-nostdin", "-loglevel", "error", "-n"]

    def ffmpeg_in_output(*args):
        subprocess.run([*ffmpeg, *args], cwd=output, check=True)

    args = ("-i", video.name, "-map", "0:v:0")
    sequence = "frames/frame-%06d.png"
    ffmpeg_in_output(*args, "-vf", f"fps={fps}", sequence)
    frame_count = len(list((output / "frames").glob("frame-*.png")))
    if frame_count:
        sample = f"{fps:g} fps"
    else:
        # A clip shorter than one sample interval can still contain a usable frame.
        ffmpeg_in_output(*args, "-fps_mode", "passthrough", sequence)
        frame_count = len(list((output / "frames").glob("frame-*.png")))
        sample = "encoded frames at original cadence"
    if not frame_count:
        raise ValueError(f"no video frames were extracted: {video}")

    stride = (frame_count + 59) // 60
    tiles = (frame_count + stride - 1) // stride
    columns = min(tiles, 6)
    rows = (tiles + columns - 1) // columns
    filters = f"select=not(mod(n\\,{stride})),scale=320:-1,tile={columns}x{rows}"
    ffmpeg_in_output("-i", sequence, "-vf", filters, "-frames:v", "1", "-update", "1", "sheet.png")
    print(f"video:  {video}")
    print(f"frames: {output / 'frames'} ({frame_count}, {sample})")
    print(f"sheet:  {output / 'sheet.png'} ({tiles} tiles, stride {stride})")
