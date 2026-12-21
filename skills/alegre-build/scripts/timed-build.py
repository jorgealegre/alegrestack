#!/usr/bin/env python3
"""Run one POSIX build with a wall-clock deadline and scoped process cleanup."""
import argparse
import math
import os
import signal
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seconds", type=float)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if not args.command or not math.isfinite(args.seconds) or args.seconds <= 0:
        parser.error("provide a positive deadline in seconds followed by the build command")
    try:
        process = subprocess.Popen(args.command, start_new_session=True)
    except OSError as exc:
        parser.exit(1, f"Could not start build: {exc}\n")
    try:
        status = process.wait(timeout=args.seconds)
        return status if status >= 0 else 128 - status
    except (subprocess.TimeoutExpired, KeyboardInterrupt) as exc:
        # This process group was created only for this invocation.
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.wait()
        if isinstance(exc, KeyboardInterrupt):
            return 130
        print(f"Build exceeded its {args.seconds:g}s deadline", file=sys.stderr)
        return 124


if __name__ == "__main__":
    sys.exit(main())
