#!/usr/bin/env python3
"""Capture an iOS Simulator recording and extract frames and a contact sheet."""

import argparse
import json
from pathlib import Path
import signal
import subprocess

from video_frames import extract_frames, positive, prepare_capture


def simulator_id(requested):
    result = subprocess.check_output(
        ["xcrun", "simctl", "list", "devices", "booted", "--json"], text=True
    )
    booted = [
        device["udid"]
        for devices in json.loads(result)["devices"].values()
        for device in devices
        if device["state"] == "Booted"
    ]
    if requested == "booted":
        if len(booted) != 1:
            raise ValueError("use an exact simulator UDID when zero or several simulators are booted")
        return booted[0]
    if requested not in booted:
        raise ValueError(f"simulator is not booted: {requested}")
    return requested


def stop_recording(recorder):
    if recorder.poll() is None:
        recorder.send_signal(signal.SIGINT)
    try:
        recorder.wait(timeout=15)
    except subprocess.TimeoutExpired:
        recorder.kill()
        recorder.wait()
        raise ValueError("simctl did not finalize the recording within 15 seconds") from None


def interrupt(*_):
    raise KeyboardInterrupt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("simulator", help="exact simulator UDID, or booted if exactly one is running")
    parser.add_argument("seconds", type=positive)
    parser.add_argument("output", type=Path, help="new or empty output directory")
    parser.add_argument("fps", nargs="?", type=positive, default=10.0)
    args = parser.parse_args()
    signal.signal(signal.SIGTERM, interrupt)

    try:
        udid = simulator_id(args.simulator)
        video = prepare_capture(args.output)
        recorder = subprocess.Popen(
            ["xcrun", "simctl", "io", udid, "recordVideo", "--codec=h264", str(video.resolve())],
            stdin=subprocess.DEVNULL,
            start_new_session=True,
        )
        try:
            try:
                recorder.wait(timeout=args.seconds)
            except subprocess.TimeoutExpired:
                pass
            else:
                raise ValueError(f"simctl stopped recording early (exit {recorder.returncode})")
        finally:
            stop_recording(recorder)
        if recorder.returncode not in (0, -signal.SIGINT, 128 + signal.SIGINT):
            raise ValueError(f"simctl could not finalize the recording (exit {recorder.returncode})")
        extract_frames(video, args.fps)
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        parser.exit(1, f"capture: {error}\n")
    except KeyboardInterrupt:
        parser.exit(130, "capture interrupted\n")


if __name__ == "__main__":
    main()
