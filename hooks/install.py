"""Add AlegreStack's hooks to each agent program's user settings, or report them.

usage: install.py <hook> install|status <program>=<settings file> ...

Both programs read the same hooks file shape and send the same payloads, so one set of
entries serves both. Codex runs a new hook only once it is trusted; install trusts the
entries it wrote, and only those, through Codex's own app server, which computes the hash.
"""
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import threading
import time

# SessionStart skips resume: a resumed session already holds START.md.
WANTED = [("SessionStart", "startup|clear|compact", "session-start"),
          ("SubagentStart", None, "subagent-start"),
          ("UserPromptSubmit", None, "user-prompt"),
          ("PreToolUse", "Bash|.*[Mm]erge.*", "pre-merge"),
          ("PreToolUse", "Agent|Task|Bash|Edit|Write|MultiEdit|NotebookEdit|apply_patch|.*spawn_agent|.*delegate_task",
           "pre-guard")]


def ours(entry, sub):
    """An entry running some clone's alegrestack-hook <sub>: install replaces it with this clone's."""
    try:
        words = shlex.split(str(entry.get("command", "")))
    except ValueError:
        return False
    return len(words) == 2 and os.path.basename(words[0]) == "alegrestack-hook" and words[1] == sub


def event_key(name):
    """Codex lists `preToolUse` for the hooks file's `PreToolUse`: compare the letters only."""
    return re.sub(r"[^a-z]", "", str(name).lower())


def written(hook):
    """{(event, exact command)} of the entries this installer writes, the only ones it trusts."""
    return {(event_key(event), f"{shlex.quote(hook)} {sub}") for event, _, sub in WANTED}


def found(groups, sub):
    return [(group, entry) for group in groups if isinstance(group, dict)
            for entry in group.get("hooks") or [] if isinstance(entry, dict) and ours(entry, sub)]


def load(path):
    try:
        with open(path) as handle:
            settings = json.load(handle)
    except FileNotFoundError:
        settings = {}
    except ValueError as error:
        sys.exit(f"alegrestack: {path} is not valid JSON ({error}). Fix it, then rerun.")
    if not isinstance(settings, dict) or not isinstance(settings.get("hooks", {}), dict):
        sys.exit(f"alegrestack: {path} has an unexpected shape. Fix it, then rerun.")
    return settings


def state_of(present, command, matcher):
    if len(present) == 1 and present[0][1].get("command") == command:
        if present[0][0].get("matcher") == matcher:
            return "installed"
        return f"installed with another matcher: {present[0][0].get('matcher')}"
    if present:
        return "installed with another command: " + "; ".join(e.get("command", "") for _, e in present)
    return "not installed"


def apply(hook, action, path):
    """Return the number of entries missing or out of date."""
    settings = load(path)
    events = settings.get("hooks", {})
    missing = 0
    for event, matcher, sub in WANTED:
        command = f"{shlex.quote(hook)} {sub}"
        groups = events.get(event)
        if not isinstance(groups, list):
            groups = []
        present = found(groups, sub)
        state = state_of(present, command, matcher)
        if action == "status":
            print(f"{path}: {event} {sub}: {state}")
            missing += state != "installed"
            continue
        if state == "installed":
            continue
        missing += 1
        group, entry = present[0] if len(present) == 1 else (None, None)
        if group is not None and group.get("hooks") == [entry]:
            # Edit our own group where it stands: Codex keys trust by a group's position.
            entry["command"] = command
            group.pop("matcher", None)
            if matcher:
                group["matcher"] = matcher
            continue
        for old_group, old_entry in present:
            old_group["hooks"].remove(old_entry)
        groups = [g for g in groups if not isinstance(g, dict) or g.get("hooks") or "hooks" not in g]
        group = {"matcher": matcher} if matcher else {}
        group["hooks"] = [{"type": "command", "command": command}]
        groups.append(group)
        events[event] = groups
    if action == "status" or not missing:
        if action == "install":
            print(f"The AlegreStack hooks are already in {path}.")
        return missing
    settings["hooks"] = events
    target = os.path.realpath(path)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    if os.path.exists(target):
        backup = f"{target}.alegrestack-backup-{time.strftime('%Y%m%d%H%M%S')}"
        shutil.copy2(target, backup)
        print(f"Backed up {path} to {backup}")
    temporary = f"{target}.alegrestack-tmp"
    with open(temporary, "w") as handle:
        json.dump(settings, handle, indent=2)
        handle.write("\n")
    if os.path.exists(target):
        shutil.copymode(target, temporary)
    os.replace(temporary, target)
    print(f"Installed the AlegreStack hooks in {path}: "
          + ", ".join(f"{sub} ({matcher})" if matcher else sub for _, matcher, sub in WANTED) + ".")
    return 0


class AppServer:
    """Codex's app server over stdio: JSON-RPC, one message per line."""

    def __init__(self, codex, home):
        env = {**os.environ, "CODEX_HOME": home}
        self.process = subprocess.Popen([codex, "app-server"], stdin=subprocess.PIPE,
                                        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                        text=True, env=env)
        # A hung server (an update prompt, a sign-in) is killed, and the caller says how to finish.
        self.deadline = threading.Timer(30, self.process.kill)
        self.deadline.start()
        self.next_id = 0
        try:
            self.call("initialize", {"clientInfo": {"name": "alegrestack", "version": "1"}})
            self.send({"jsonrpc": "2.0", "method": "initialized"})
        except BaseException:
            # The caller never gets this server to close: stop the deadline here, or install waits it out.
            self.close()
            raise

    def send(self, message):
        self.process.stdin.write(json.dumps(message) + "\n")
        self.process.stdin.flush()

    def call(self, method, params):
        self.next_id += 1
        self.send({"jsonrpc": "2.0", "id": self.next_id, "method": method, "params": params})
        for line in self.process.stdout:
            message = json.loads(line)
            if message.get("id") == self.next_id and "method" not in message:
                if "error" in message:
                    raise RuntimeError(f"{method}: {message['error']}")
                return message["result"]
        raise RuntimeError(f"{method}: the app server closed")

    def close(self):
        self.deadline.cancel()
        self.process.kill()
        self.process.wait()


def listed(server, hook, path):
    """(our entries in path as Codex lists them, those not yet trusted): exact command and event only."""
    hooks = server.call("hooks/list", {"cwds": [os.path.expanduser("~")]})["data"][0]["hooks"]
    exact = written(hook)
    mine = [h for h in hooks if os.path.realpath(h.get("sourcePath") or "") == os.path.realpath(path)
            and (event_key(h.get("eventName", "")), h.get("command")) in exact]
    return mine, [h for h in mine if h.get("trustStatus") not in ("trusted", "managed")]


def missing(entries):
    """How many of the entries we write are absent from the listed ones."""
    return len(WANTED) - len({(event_key(h.get("eventName", "")), h.get("command")) for h in entries})


def codex_trust(hook, action, path):
    """Trust our Codex hooks (install) or report their trust (status). Return the unfinished count."""
    codex = os.environ.get("ALEGRESTACK_CODEX") or shutil.which("codex") or next(
        (c for c in ("/opt/homebrew/bin/codex", "/usr/local/bin/codex", "/Applications/ChatGPT.app/"
                     "Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex")
         if os.access(c, os.X_OK)), None)
    # Codex's own home, where it keeps config.toml; never the folder a linked hooks file lives in.
    home = os.environ.get("CODEX_HOME") or os.path.expanduser("~/.codex")
    if not codex or not os.access(codex, os.X_OK):
        print("Codex is not installed, so its hooks' trust was not checked. Once it is, open Codex "
              "and run /hooks to trust the AlegreStack entries.", file=sys.stderr)
        return int(action == "status")
    server = None
    try:
        server = AppServer(codex, home)
        mine, waiting = listed(server, hook, path)
        if action == "status":
            for h in mine:
                print(f"{path}: {h.get('eventName')} {h.get('command', '').split()[-1]}: "
                      f"Codex trust {h.get('trustStatus')}")
            return len(waiting) + bool(missing(mine))
        if missing(mine):
            raise RuntimeError(f"hooks/list shows {len(WANTED) - missing(mine)} of the {len(WANTED)} "
                               f"AlegreStack entries in {path}")
        if waiting:
            server.call("config/batchWrite", {
                "edits": [{"keyPath": "hooks.state", "mergeStrategy": "upsert",
                           "value": {h["key"]: {"trusted_hash": h["currentHash"]} for h in waiting}}],
                "reloadUserConfig": True})
            # Done only when Codex itself lists every entry as trusted after the write.
            mine, still = listed(server, hook, path)
            if missing(mine) or still:
                trusted = [h for h in mine if h not in still]
                raise RuntimeError(f"after the write, hooks/list shows {len(WANTED) - missing(trusted)} "
                                   f"of the {len(WANTED)} AlegreStack entries in {path} trusted")
            print(f"Trusted {len(waiting)} AlegreStack hook(s) in Codex ({home}/config.toml).")
        return 0
    except (OSError, ValueError, KeyError, IndexError, RuntimeError) as error:
        print(f"alegrestack: could not trust the AlegreStack hooks in Codex ({error}). Open Codex and "
              f"run /hooks to trust them.", file=sys.stderr)
        return 1
    finally:
        if server:
            server.close()


def main():
    hook, action, *targets = sys.argv[1:]
    unfinished = 0
    for target in targets:
        program, _, path = target.partition("=")
        unfinished += apply(hook, action, path)
        if program == "codex" and (action == "install" or os.path.exists(path)):
            unfinished += codex_trust(hook, action, path)
    return 1 if unfinished else 0


if __name__ == "__main__":
    sys.exit(main())
