#!/usr/bin/env python3
"""Keep an offline record of comparable design captures and explicit decisions."""

import argparse
from datetime import datetime, timezone
import fcntl
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
import zlib


CAPTURE_ID = re.compile(r"[a-z0-9][a-z0-9-]{0,63}")
CONTEXT_FIELDS = ("flow", "state", "fixture", "platform", "viewport", "pose", "theme", "text_scale")
METADATA_FIELDS = (*CONTEXT_FIELDS, "source_revision")
OUTCOMES = ("accept", "reject", "revise")
MAX_PNG_BYTES = 32 * 1024 * 1024
MAX_PIXELS = 20_000_000
MAX_JSON_BYTES = 256 * 1024


def nonblank(value):
    if not isinstance(value, str) or not value.strip() or len(value) > 2_000:
        raise ValueError("Use 1 to 2,000 characters of text")
    return value.strip()


def read_file(path, limit):
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as source:
        if not stat.S_ISREG(os.fstat(source.fileno()).st_mode):
            raise ValueError(f"Expected a regular file: {path}")
        data = source.read(limit + 1)
    if len(data) > limit:
        raise ValueError(f"File exceeds {limit} bytes: {path}")
    return data


def read_json(path):
    value = json.loads(read_file(path, MAX_JSON_BYTES))
    if not isinstance(value, dict):
        raise ValueError(f"Expected a JSON object: {path}")
    return value


def write_json(path, record):
    with path.open("x", encoding="utf-8") as output:
        json.dump(record, output, indent=2, ensure_ascii=False)
        output.write("\n")


def read_png(path):
    data = read_file(path, MAX_PNG_BYTES)
    if len(data) < 45 or data[:16] != b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR":
        raise ValueError(f"Expected a PNG screenshot: {path}")
    size = struct.unpack_from(">II", data, 16)
    if not all(size) or size[0] * size[1] > MAX_PIXELS:
        raise ValueError(f"PNG dimensions exceed the supported range: {path}")

    offset = 8
    depth, mode, compression, filtering, interlaced = struct.unpack_from(">5B", data, 24)
    channels = {0: 1, 2: 3, 4: 2, 6: 4}
    if depth not in (8, 16) or mode not in channels or compression or filtering or interlaced:
        raise ValueError("Export a non-interlaced RGB or grayscale PNG with 8 or 16 bits per channel")
    stride = size[0] * channels[mode] * (depth // 8) + 1
    expected = size[1] * stride
    compressed = bytearray()
    view = memoryview(data)
    while offset + 12 <= len(data):
        length, kind = struct.unpack_from(">I4s", data, offset)
        end = offset + 8 + length
        if end + 4 > len(data) or zlib.crc32(view[offset + 4:end]) != struct.unpack_from(">I", data, end)[0]:
            break
        if (kind == b"IHDR" and offset != 8) or (kind[0] < 97 and kind not in (b"IHDR", b"PLTE", b"IDAT", b"IEND")):
            break
        if kind == b"IDAT":
            compressed.extend(view[offset + 8:end])
        offset = end + 4
        if kind == b"acTL":
            raise ValueError(f"Use a still PNG screenshot: {path}")
        if kind == b"IEND":
            if length or offset != len(data):
                break
            decoder = zlib.decompressobj()
            pixels = decoder.decompress(compressed, expected + 1)
            if (len(pixels) != expected or not decoder.eof or decoder.unused_data
                    or any(pixels[i] > 4 for i in range(0, expected, stride))):
                raise ValueError("Invalid screenshot pixel data")
            return data, size
    raise ValueError(f"Invalid PNG chunks: {path}")


def verify_files(folder, record):
    data = read_file(folder / "screenshot.png", MAX_PNG_BYTES)
    if sha256(data).hexdigest() != record["image_sha256"]:
        raise ValueError("Archived screenshot changed")
    if record["baseline"] is not None:
        html = read_file(folder / "review.html", MAX_PNG_BYTES * 3)
        if sha256(html).hexdigest() != record["review_sha256"]:
            raise ValueError("Archived comparison changed")
    return data


def read_history(project, evidence):
    captures, decisions = {}, {}
    for entry in sorted(evidence.iterdir()):
        if not CAPTURE_ID.fullmatch(entry.name):
            continue
        if entry.is_symlink() or not entry.is_dir():
            raise ValueError(f"Expected a capture directory: {entry}")
        capture = read_json(entry / "capture.json")
        if capture["project"] != str(project) or capture["id"] != entry.name:
            raise ValueError(f"Capture does not belong to this project or ID: {entry}")
        captures[entry.name] = capture
        decision = entry / "decision.json"
        if os.path.lexists(decision):
            decisions[entry.name] = read_json(decision)

    if not captures:
        return captures, decisions, None

    next_accepted = {}
    for capture_id, capture in captures.items():
        parent = capture["baseline"]
        decision = decisions.get(capture_id)
        if parent is not None and parent not in captures:
            raise ValueError(f"Missing baseline for capture {capture_id}")
        if decision is not None and (parent is None or decision["outcome"] not in OUTCOMES):
            raise ValueError(f"Invalid decision for capture {capture_id}")
        if parent is None or (decision and decision["outcome"] == "accept"):
            if parent in next_accepted:
                raise ValueError("History contains conflicting baselines")
            next_accepted[parent] = capture_id

    baseline = next_accepted.pop(None, None)
    if baseline is None:
        raise ValueError("History is missing its first capture")
    while baseline in next_accepted:
        baseline = next_accepted.pop(baseline)
    if next_accepted:
        raise ValueError("History contains a disconnected acceptance")
    return captures, decisions, baseline


def capture(args, project, evidence, baseline):
    dest = evidence / args.id
    if os.path.lexists(dest):
        raise ValueError(f"Capture already exists: {args.id}")
    metadata = read_json(args.metadata)
    if set(metadata) != set(METADATA_FIELDS):
        raise ValueError(f"Metadata must contain exactly: {', '.join(METADATA_FIELDS)}")
    metadata = {key: nonblank(value) for key, value in metadata.items()}
    data, size = read_png(args.png)
    task = None
    if baseline:
        task = nonblank(args.task)
        mismatched = [key for key in CONTEXT_FIELDS if baseline["metadata"][key] != metadata[key]]
        if mismatched:
            raise ValueError(f"Capture context differs: {', '.join(mismatched)}")
        if tuple(baseline["pixel_size"]) != size:
            raise ValueError("Capture pixel dimensions differ from the baseline")

    with TemporaryDirectory(prefix=".pending-", dir=evidence) as temp:
        staging = Path(temp)
        screenshot = staging / "screenshot.png"
        screenshot.write_bytes(data)
        if baseline:
            original = staging / "original.png"
            original.write_bytes(verify_files(evidence / baseline["id"], baseline))
            pair = Path(__file__).resolve().with_name("pair.py")
            result = subprocess.run(
                [sys.executable, str(pair), str(original), str(screenshot),
                 str(staging / "review.html"), "--task", task],
                check=False, capture_output=True, text=True,
            )
            original.unlink()
            if result.returncode:
                raise ValueError(f"Could not create the review pair: {result.stderr.strip()}")
        write_json(staging / "capture.json", {
            "id": args.id, "project": str(project), "recorded_at": timestamp(),
            "baseline": baseline["id"] if baseline else None,
            "image_sha256": sha256(data).hexdigest(),
            "review_sha256": sha256((staging / "review.html").read_bytes()).hexdigest() if baseline else None,
            "metadata": metadata, "pixel_size": size, "task": task,
        })
        staging.rename(dest)
    print(dest / ("review.html" if baseline else "screenshot.png"))


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def project_root(path):
    project = Path(path).resolve(strict=True)
    if not project.is_dir():
        raise ValueError("Project must be an existing directory")
    if not any(os.path.lexists(parent / ".git") for parent in (project, *project.parents)):
        return project
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    result = subprocess.run(
        ["git", "-C", str(project), "rev-parse", "--path-format=absolute", "--git-common-dir"],
        check=False, capture_output=True, text=True, env=env,
    )
    if result.returncode:
        raise ValueError(f"Could not identify the Git checkout for {project}")
    common = Path(result.stdout.removesuffix("\n")).resolve(strict=True)
    return common.parent if common.name == ".git" else common


def run(args, project, evidence):
    captures, decisions, baseline = read_history(project, evidence)
    if args.command == "status":
        print(f"Baseline: {baseline or '(none)'}")
        for capture_id, record in sorted(captures.items(), key=lambda item: item[1]["recorded_at"]):
            if record["baseline"] is None:
                outcome = "first capture"
            else:
                outcome = decisions.get(capture_id, {}).get("outcome", "pending")
            print(f"{capture_id}: {outcome}")
    elif args.command == "start":
        if baseline or any(item.name != ".design-history" and not item.name.startswith(".pending-") for item in evidence.iterdir()):
            raise ValueError("Start in a fresh evidence directory")
        marker = evidence / ".design-history"
        if evidence.name == "history" and (evidence.parent / "project.json").exists():
            raise ValueError("Use a context folder below history_root")
        marker.touch(exist_ok=False)
        try:
            capture(args, project, evidence, None)
        except Exception:
            if not (evidence / args.id).exists():
                marker.unlink()
            raise
    elif args.command == "compare":
        if baseline is None:
            raise ValueError("Use start to record the first capture")
        capture(args, project, evidence, captures[baseline])
    else:
        candidate = captures.get(args.id)
        if candidate is None or candidate["baseline"] is None:
            raise ValueError(f"No comparison for capture {args.id}")
        if args.id in decisions:
            raise ValueError(f"Decision already exists for {args.id}")
        if args.outcome == "accept" and candidate["baseline"] != baseline:
            raise ValueError(f"Baseline changed to {baseline}. Compare again before accepting.")
        for item in (candidate, captures[candidate["baseline"]]):
            verify_files(evidence / item["id"], item)
        decision = evidence / args.id / "decision.json"
        with TemporaryDirectory(prefix=".pending-", dir=evidence) as temp:
            staged = Path(temp) / "decision.json"
            write_json(staged, {
                "decided_by": nonblank(args.decided_by), "source": nonblank(args.source),
                "outcome": args.outcome, "reason": nonblank(args.reason), "recorded_at": timestamp(),
            })
            os.link(staged, decision)
        print(decision)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, type=Path, help="existing project directory")
    parser.add_argument("--evidence", required=True, type=Path, help="dedicated local directory outside Git")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("status", help="show the current baseline and recorded outcomes")
    for name, help_text in (("start", "record the first capture"), ("compare", "pair a candidate with the baseline")):
        command = commands.add_parser(name, help=help_text)
        command.add_argument("id", metavar="ID")
        command.add_argument("png", metavar="PNG", type=Path)
        command.add_argument("--metadata", required=True, type=Path)
        if name == "compare":
            command.add_argument("--task", required=True)
    decide = commands.add_parser("decide", help="record an explicit outcome and reason")
    decide.add_argument("id", metavar="ID")
    decide.add_argument("outcome", choices=OUTCOMES)
    decide.add_argument("--reason", required=True)
    decide.add_argument("--decided-by", required=True)
    decide.add_argument("--source", required=True, help="Reference to the explicit decision")
    if len(sys.argv) == 1:
        parser.print_help()
        return

    args = parser.parse_args()
    try:
        if args.command != "status" and not CAPTURE_ID.fullmatch(args.id):
            raise ValueError("Use an ID of up to 64 lowercase letters, digits, or hyphens, starting with a letter or digit")
        checkout, evidence = args.project.resolve(strict=True), args.evidence.resolve()
        project = project_root(checkout)
        if (any(evidence.is_relative_to(root) or root.is_relative_to(evidence) for root in (project, checkout))
                or any(os.path.lexists(path / ".git") or path.name == ".git"
                       for path in (evidence, *evidence.parents))):
            raise ValueError("Evidence must be outside the project and Git checkouts")
        os.umask(0o077)
        if args.command == "start":
            if any(os.path.lexists(folder / ".design-history") for folder in evidence.parents):
                raise ValueError("Choose a sibling directory, outside the existing history")
            evidence.mkdir(mode=0o700, parents=True, exist_ok=True)
        elif args.command == "status" and not evidence.exists():
            print("Baseline: (none)")
            return

        fd = os.open(evidence, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            fcntl.flock(fd, fcntl.LOCK_SH if args.command == "status" else fcntl.LOCK_EX)
            run(args, project, evidence)
        finally:
            os.close(fd)
    except (OSError, ValueError, KeyError, TypeError, zlib.error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
