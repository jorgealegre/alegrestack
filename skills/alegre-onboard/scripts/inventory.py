#!/usr/bin/env python3
"""List tracked workflow sources, helper commands and initialized component repos."""
import argparse
import json
import os
import subprocess
from pathlib import Path


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])


def workflow_file(path):
    f = Path(path)
    parts = tuple(part.lower() for part in f.parts)
    if f.name in {"AGENTS.md", "CLAUDE.md", "SKILL.md", "skills-lock.json", "ALEGRESTACK.md", "package.json"}:
        return True
    if f.name in {"README.md", "Fastfile", "Makefile", "justfile"} and len(f.parts) <= 2:
        return True
    if any(part in {"references", "fixtures", "__snapshots__"} for part in parts):
        return False
    if parts[0] in {".agents", ".claude", ".cursor", ".codex", ".github", ".githooks", ".husky"}:
        return True
    return any(part in {"scripts", "bin", "tools", "ci_scripts", "fastlane"} for part in parts)


def inventory(root, seen):
    if root in seen:
        return
    seen.add(root)
    print(f"\nRepository {root}")
    submodules = []
    tracked = set()
    for record in git(root, "ls-files", "-z", "--stage").split(b"\0"):
        if not record:
            continue
        header, path_bytes = record.split(b"\t", 1)
        path = os.fsdecode(path_bytes)
        tracked.add(path)
        mode, _, stage = header.split()
        if stage != b"0" or path == ".alegrestack":
            continue
        if mode == b"160000":
            submodules.append(path)
        elif workflow_file(path):
            print(" ", path)
            if Path(path).name == "package.json" and mode in (b"100644", b"100755"):
                manifest = root / path
                try:
                    # A working-tree symlink may replace a tracked file. Stay inside this checkout.
                    if manifest.is_file() and not manifest.is_symlink() and root in manifest.resolve().parents and manifest.stat().st_size <= 1_000_000:
                        scripts = json.loads(manifest.read_bytes()).get("scripts", {})
                        if isinstance(scripts, dict) and scripts:
                            print("    package scripts:", ", ".join(sorted(scripts)))
                except (OSError, ValueError, AttributeError):
                    print("    inspect this manifest manually")
    for path_bytes in git(root, "ls-files", "-z", "--others", "--exclude-standard").split(b"\0"):
        path = os.fsdecode(path_bytes)
        if path and workflow_file(path):
            print(f"  local: {path}")
            tracked.add(path)
    hooks = subprocess.run(["git", "-C", str(root), "config", "--get", "core.hooksPath"],
                           capture_output=True, text=True)
    if hooks.returncode == 0:
        print(f"  configured Git hooks path: {hooks.stdout.strip()}")
    # Git omits machine-local agent tools, including ignored links to shared skills.
    # List names only. Never traverse a symlinked checkout or read a setting's contents.
    for host in (".agents", ".claude", ".cursor", ".codex"):
        folder = root / host
        if folder.is_symlink():
            if host not in tracked:
                print(f"  local link: {host}")
            continue
        for current, directories, files in os.walk(folder):
            directories[:] = sorted(name for name in directories if name not in {
                ".git", "node_modules", "__pycache__", "cache", "sessions", "history", "projects",
            })
            for name in files + [d for d in directories if (Path(current) / d).is_symlink()]:
                path = (Path(current) / name).relative_to(root).as_posix()
                if path not in tracked and workflow_file(path):
                    print(f"  local: {path}")
    for path in submodules:
        child = (root / path).resolve()
        if root in child.parents and (child / ".git").exists():
            inventory(child, seen)
        else:
            print(f"  Component not inspected: {path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", nargs="?", default=".")
    arguments = parser.parse_args()
    project = Path(os.fsdecode(git(arguments.project, "rev-parse", "--show-toplevel")).rstrip("\n")).resolve()
    inventory(project, set())
