#!/usr/bin/env python3
"""Measure frame-to-frame change and moving bounds in a PNG sequence."""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass, field
import math
from pathlib import Path

from video_frames import positive


@dataclass
class Frame:
    number: int
    path: Path
    bounds: tuple[float, float, float, float] | None
    pixels: int
    difference: float
    bands: int
    flags: list[str] = field(default_factory=list)


def region(value):
    try:
        x, y, width, height = map(float, value.split(","))
    except ValueError:
        raise argparse.ArgumentTypeError("expected x,y,width,height") from None
    if not all(map(math.isfinite, (x, y, width, height))) or min(x, y) < 0 or min(width, height) <= 0:
        raise argparse.ArgumentTypeError("origin must be non-negative and dimensions positive")
    return x, y, width, height


def crop(path, box, size=None):
    with Image.open(path) as image:
        if size is not None and image.size != size:
            raise ValueError(f"frame dimensions differ from the reference: {path}")
        if box[2] > image.width or box[3] > image.height:
            raise ValueError(f"region extends beyond the frame: {path}")
        return image.crop(box).convert("RGB"), image.size


def luminance(image):
    rgb = np.asarray(image, dtype=np.float32)
    return rgb @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)


def measure_frames(paths, args):
    x, y, width, height = args.region
    scale = args.scale
    box = tuple(int(value * scale) for value in (x, y, x + width, y + height))
    if box[0] >= box[2] or box[1] >= box[3]:
        raise ValueError("region must include at least one pixel")

    reference, size = crop(paths[args.ref - 1], box)
    reference = luminance(reference)
    frames = []
    previous = None
    for index, path in enumerate(paths, 1):
        image, _ = crop(path, box, size)
        current = luminance(image)
        moving = np.abs(current - reference) > args.contrast
        y_pixels, x_pixels = np.nonzero(moving)
        bounds = None
        bands = 0
        if x_pixels.size:
            left = x_pixels.min()
            top = y_pixels.min()
            bounds = (
                left / scale, top / scale,
                (x_pixels.max() - left + 1) / scale, (y_pixels.max() - top + 1) / scale,
            )
            bands = 1 + np.count_nonzero(np.diff(np.flatnonzero(moving.any(axis=1))) > args.gap)
        difference = float(np.abs(current - previous).mean()) if previous is not None else 0.0
        frames.append(Frame(index, path, bounds, x_pixels.size, difference, bands))
        previous = current
    return frames, box


def flag_frames(frames, args):
    changes = [frame.difference for frame in frames if frame.difference > 0.05]
    median = float(np.median(changes)) if changes else 0.0
    previous = None
    for frame in frames:
        if previous and previous.bounds and frame.bounds:
            dx = frame.bounds[0] - previous.bounds[0]
            dy = frame.bounds[1] - previous.bounds[1]
            if max(abs(dx), abs(dy)) > args.jump:
                frame.flags.append(f"snap dx={dx:+.1f} dy={dy:+.1f}")
        if median and frame.difference > args.spike * median:
            frame.flags.append(f"spike diff={frame.difference:.1f} (median {median:.1f})")
        if frame.bands > 1:
            frame.flags.append(f"ghost bands={frame.bands}")
        previous = frame
    return median


def write_metrics(frames, args):
    output = args.out or args.frames
    output.mkdir(parents=True, exist_ok=True)
    with (output / "metrics.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["frame", "t", "x", "y", "w", "h", "moving_px", "diff", "bands", "flags"])
        for frame in frames:
            time = (frame.number - 1) / args.fps
            bounds = [f"{value:.2f}" for value in frame.bounds] if frame.bounds else [""] * 4
            writer.writerow([
                frame.number, f"{time:.3f}", *bounds, frame.pixels,
                f"{frame.difference:.2f}", frame.bands, "; ".join(frame.flags),
            ])
    return output


def write_strip(frames, flagged, box, output):
    keep = sorted({
        index for frame in flagged for index in range(frame.number - 2, frame.number + 1)
        if 0 <= index < len(frames)
    })[:24]
    width = box[2] - box[0]
    height = box[3] - box[1]
    strip = Image.new("RGB", (width * len(keep), height))
    for column, index in enumerate(keep):
        tile, _ = crop(frames[index].path, box)
        strip.paste(tile, (column * width, 0))
    path = output / "strip.png"
    strip.save(path)
    print(f"strip: {path} frames {[frames[index].path.name for index in keep]}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frames", type=Path, help="directory of consistently sized PNGs in filename order")
    parser.add_argument("--region", required=True, type=region, metavar="X,Y,W,H")
    parser.add_argument("--ref", type=int, default=1, help="1-based reference frame (default: 1)")
    parser.add_argument("--scale", type=positive, default=1.0, help="pixels per region unit (default: 1)")
    parser.add_argument("--fps", type=positive, default=10.0, help="rate of uniformly sampled frames (default: 10)")
    parser.add_argument("--jump", type=positive, default=4.0, help="distance that flags a snap (default: 4)")
    parser.add_argument("--spike", type=positive, default=6.0, help="median change multiple for spikes (default: 6)")
    parser.add_argument("--contrast", type=positive, default=40.0, help="minimum luminance change (default: 40)")
    parser.add_argument("--gap", type=int, default=18, help="blank pixel rows between bands (default: 18)")
    parser.add_argument("--out", type=Path, help="output directory (default: frames directory)")
    parser.add_argument("--strip", action="store_true", help="write crops around flagged frames")
    args = parser.parse_args()
    if args.gap < 1:
        parser.error("--gap must be positive")

    global np, Image
    try:
        import numpy as np
        from PIL import Image
    except ImportError:
        parser.exit(1, "motion-metrics: install numpy and pillow in the selected Python environment\n")

    try:
        paths = sorted(
            path for path in args.frames.glob("*.png") if path.is_file() and path.name != "strip.png"
        )
        if not paths:
            raise ValueError(f"no PNG frames found: {args.frames}")
        if not 1 <= args.ref <= len(paths):
            raise ValueError(f"--ref must be between 1 and {len(paths)}")
        frames, box = measure_frames(paths, args)
        median = flag_frames(frames, args)
        output = write_metrics(frames, args)
        moving = sum(frame.pixels > 0 for frame in frames)
        flagged = [frame for frame in frames if frame.flags]
        if not moving:
            print("still: no pixels in the region exceeded the contrast threshold against the reference")
        print(
            f"{len(frames)} frames, ref frame {args.ref}, median diff {median:.2f}, "
            f"{moving} frames with motion, {len(flagged)} flagged"
        )
        print(f"metrics: {output / 'metrics.csv'}")
        for frame in flagged:
            time = (frame.number - 1) / args.fps
            print(f"  {frame.path.name} t={time:.3f}s {'; '.join(frame.flags)}")
        if args.strip and flagged:
            write_strip(frames, flagged, box, output)
    except (OSError, ValueError, OverflowError) as error:
        parser.exit(1, f"motion-metrics: {error}\n")


if __name__ == "__main__":
    main()
