"""Fail when a tracked file or a commit message names something private.

This repository is public. The private terms are never written here; they are read at run time from
this machine:
- the projects in ${XDG_CONFIG_HOME:-~/.config}/alegrestack/projects: each folder's name and its
  origin repository's name, except this repository's own;
- `git config user.email` and the home directory;
- ${XDG_CONFIG_HOME:-~/.config}/alegrestack/private-terms, one term per line (`#` starts a comment).
  A line like `ABC-` is a ticket prefix: it matches `ABC-123`. Any other line matches as a whole
  word, ignoring case, spaces, hyphens and underscores between its parts.
These patterns hold everywhere, in CI too: a path under /Users/<name>/ or /home/<name>/, and an
email address that is not a noreply or example one.

Usage: python3 checks/public.py [root] [--message TEXT] [--message-file PATH] [--commits RANGE]
"""
import argparse
import os
from pathlib import Path
import re
import subprocess
import sys

PLACEHOLDER_USERS = {"you", "user", "username", "me", "name", "example", "runner", "someone", "shared", "profile",
                     "owner", "dev", "ubuntu", "node", "app", "admin", "linuxbrew"}
PLACEHOLDER_MAIL = re.compile(r"(^|[.@])(noreply|no-reply|users\.noreply\.github\.com|example\.(com|org|net)"
                              r"|[\w-]+\.example|localhost)$", re.IGNORECASE)
EMAIL = re.compile(r"(?<![\w.+-])([\w.+-]+)@((?:[\w-]+\.)+[A-Za-z]{2,})\b")
HOME_PATH = re.compile(r"(?<![\w.-])/(?:Users|home)/([A-Za-z0-9._-]+)")


def config_dir():
    return Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "alegrestack"


def git(*args, cwd):
    result = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else ""


def repo_name(url):
    return re.sub(r"\.git$", "", url.rstrip("/")).replace(":", "/").rsplit("/", 1)[-1]


def word_pattern(term):
    parts = [p for p in re.split(r"[\s_-]+|(?<=[a-z0-9])(?=[A-Z])", term.strip()) if p]
    body = r"[\s_-]?".join(re.escape(p) for p in parts)
    return re.compile(rf"(?<![A-Za-z0-9]){body}(?![A-Za-z0-9])", re.IGNORECASE)


def private_terms(root):
    """Return (label, pattern) pairs built from this machine's registry and private terms."""
    own = {repo_name(git("remote", "get-url", "origin", cwd=root)).lower(), root.name.lower(), "alegrestack"}
    terms, prefixes = set(), set()
    registry = config_dir() / "projects"
    if registry.is_file():
        for line in registry.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            folder = Path(os.path.expanduser(line))
            if folder.resolve() == root.resolve():
                continue
            terms.add(folder.name)
            if folder.is_dir():
                origin = git("remote", "get-url", "origin", cwd=folder)
                if origin:
                    terms.add(repo_name(origin))
    extra = config_dir() / "private-terms"
    if extra.is_file():
        for line in extra.read_text().splitlines():
            line = line.split("#", 1)[0].strip()
            if re.fullmatch(r"[A-Z]{2,5}-", line):
                prefixes.add(line[:-1])
            elif line:
                terms.add(line)
    patterns = [("private term", word_pattern(t)) for t in sorted(terms) if t and t.lower() not in own]
    if prefixes:
        patterns.append(("ticket id", re.compile(rf"\b(?:{'|'.join(sorted(prefixes))})-\d+\b", re.IGNORECASE)))
    email = git("config", "user.email", cwd=root)
    if email and not PLACEHOLDER_MAIL.search(email.split("@")[-1]):
        patterns.append(("git email", re.compile(re.escape(email), re.IGNORECASE)))
    home = str(Path.home())
    if home not in ("/", "") and not home.startswith("/root"):
        patterns.append(("home path", re.compile(re.escape(home) + r"(?![\w.-])")))
    return patterns


def generic_hits(line):
    for match in HOME_PATH.finditer(line):
        if match.group(1).lower() not in PLACEHOLDER_USERS:
            yield "user path", match.group(0)
    for match in EMAIL.finditer(line):
        local, domain = match.groups()
        if local.lower() == "git" or PLACEHOLDER_MAIL.search(domain) or PLACEHOLDER_MAIL.search(local):
            continue
        yield "email", match.group(0)


def scan(text, where, patterns):
    hits = []
    for number, line in enumerate(text.splitlines(), 1):
        found = list(generic_hits(line))
        found += [(label, m.group(0)) for label, pattern in patterns for m in pattern.finditer(line)]
        hits += [f"{where}:{number}: {label}: {value}" for label, value in found]
    return hits


def show(root, *args):
    result = subprocess.run(["git", "-c", "core.quotePath=false", "show", "--no-color", "--no-ext-diff", "--no-textconv",
                             "--diff-merges=first-parent", "--format=", *args], cwd=root, capture_output=True)
    return result.stdout.decode("utf-8", errors="replace")


def added_lines(patch):
    """Yield (path, line number, text) for each added line. `+++` is a header only outside a hunk."""
    path, number, old, new = "?", 0, 0, 0
    for line in patch.splitlines():
        if old > 0 or new > 0:
            if line.startswith("+"):
                yield path, number, line[1:]
                number, new = number + 1, new - 1
            elif line.startswith("-"):
                old -= 1
            elif line.startswith(" "):
                number, old, new = number + 1, old - 1, new - 1
        elif line.startswith("+++ "):
            path = line[6:] if line.startswith("+++ b/") else line[4:]
        elif line.startswith("@@"):
            match = re.match(r"@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", line)
            if match:
                old = int(match.group(1) or 1)
                number, new = int(match.group(2)), int(match.group(3) or 1)


def commit_hits(root, commits, patterns):
    """Scan each commit in the range: its message, emails, changed paths and added lines."""
    result = subprocess.run(["git", "log", "--format=%H%x00%ae%x00%ce%x00%B%x01", commits], cwd=root,
                            capture_output=True, text=True)
    if result.returncode:
        print(f"public check: cannot read commits {commits}: {result.stderr.strip()}", file=sys.stderr)
        return None
    hits = []
    for entry in filter(str.strip, result.stdout.split("\x01")):
        sha, author, committer, body = entry.strip().split("\0", 3)
        where = f"commit {sha[:12]}"
        hits += scan(body, where, patterns)
        for label, email in (("author email", author), ("committer email", committer)):
            local, _, domain = email.rpartition("@")
            if not (PLACEHOLDER_MAIL.search(domain) or PLACEHOLDER_MAIL.search(local)) or scan(email, "", patterns):
                hits.append(f"{where}: {label}: {email}")
        for path in show(root, "--name-only", sha).splitlines():
            hits += [f"{where}: {path}: {hit.split(': ', 1)[1]}" for hit in scan(path, "", patterns)]
        for path, number, text in added_lines(show(root, "-U0", sha)):
            hits += [f"{where} {path}:+{number}: {hit.split(': ', 1)[1]}" for hit in scan(text, "", patterns)]
    return hits


def tracked_files(root):
    out = subprocess.run(["git", "ls-files", "-z"], cwd=root, capture_output=True, check=True).stdout
    return [name for name in out.decode().split("\0") if name]


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("root", nargs="?", default=Path(__file__).resolve().parents[1], type=Path)
    parser.add_argument("--message", action="append", default=[], help="a commit message or PR text to check")
    parser.add_argument("--message-file", action="append", default=[], type=Path)
    parser.add_argument("--commits", help="also check the messages of these commits, e.g. origin/main..HEAD")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    patterns = private_terms(root)
    hits = []
    for name in tracked_files(root):
        path = root / name
        if not path.is_file() or path.is_symlink():
            continue
        data = path.read_bytes()
        if b"\0" in data[:8192]:
            continue
        hits += scan(data.decode("utf-8", errors="replace"), name, patterns)
    messages = [("message", text) for text in args.message]
    messages += [(str(p), p.read_text()) for p in args.message_file]
    if args.commits:
        commits = commit_hits(root, args.commits, patterns)
        if commits is None:
            return 2
        hits += commits
    for where, text in messages:
        hits += scan(text, where, patterns)
    for hit in hits:
        print(hit)
    print(f"public check: {len(hits)} hit(s) with {len(patterns)} private pattern(s) from this machine", file=sys.stderr)
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
