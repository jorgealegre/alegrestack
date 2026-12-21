"""Bring the master clone and every enrolled project on this machine to the stack's published main.

usage: propagate.py <master clone> <registry> [<project> ...]

1. Fast-forward the master clone, which the user-level hooks, helper links and command run from.
   Unless it is then on main at origin/main, stop: nothing is refreshed and no project moves.
2. Refresh the user-level hooks and links from it.
3. In each enrolled project (the registry, or the projects named): in a temporary worktree of its
   origin/main, sync the pin, commit what sync wrote, and push exactly that commit to origin's main.
   Then fast-forward the user's main checkout, only when nothing there can be lost.
A project that cannot move is skipped with the reason; the exit status says one was, or that the
hooks or links could not be refreshed. A checkout left as it is after a push is not a failure.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TIMEOUT = 300


def run(command):
    """Run a command with a deadline, so a hung network call or prompt cannot stall every project."""
    try:
        return subprocess.run(command, capture_output=True, text=True, timeout=TIMEOUT,
                              stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise Skip(f"`{' '.join(map(str, command[:3]))}` did not finish ({error})")


def git(directory, *args, check=True):
    result = run(["git", "-C", str(directory), *args])
    if check and result.returncode != 0:
        raise Skip(f"`git {' '.join(args)}` failed: {(result.stderr or result.stdout).strip()}")
    return result.stdout.strip()


class Skip(Exception):
    pass


def fast_forward(stack):
    """Move the master clone to origin/main; return the published revision. Raises Skip offline."""
    git(stack, "fetch", "--quiet", "origin", "main")
    target = git(stack, "rev-parse", "origin/main")
    head = git(stack, "rev-parse", "HEAD")
    # sync runs from this clone's files: an uncommitted edit here would reach every project.
    if git(stack, "status", "--porcelain", "--untracked-files=no"):
        return target, "left as it is: it has uncommitted changes"
    if head == target:
        return target, "current"
    if git(stack, "branch", "--show-current") != "main":
        return target, "left as it is: not on main"
    if run(["git", "-C", stack, "merge-base", "--is-ancestor", head, target]).returncode:
        return target, "left as it is: it has commits origin/main lacks"
    try:
        git(stack, "merge", "--quiet", "--ff-only", "origin/main")
    except Skip as error:
        return target, f"left as it is: {error}"
    return target, f"moved to {target[:7]}"


def move(stack, project, target):
    """Move one project's pin to target on its origin's main. Return what happened.

    The commit is made in a temporary worktree of origin/main, which holds only what sync writes,
    and pushed by itself. The user's checkout changes only by a clean fast-forward afterwards.
    """
    if not (project / "ALEGRESTACK.md").is_file():
        raise Skip("not enrolled (no ALEGRESTACK.md)")
    if git(project, "rev-parse", "--show-toplevel") != str(project):
        raise Skip("not a project root")
    git(project, "fetch", "--quiet", "origin", "main")
    base = git(project, "rev-parse", "refs/remotes/origin/main")
    if run(["git", "-C", str(project), "cat-file", "-e", f"{base}:ALEGRESTACK.md"]).returncode:
        raise Skip("origin/main has no ALEGRESTACK.md, so it is not enrolled there")
    pin = git(project, "rev-parse", f"{base}:.alegrestack")
    if pin == target:
        return "current" + local_update(project, moved=False)
    scratch = Path(tempfile.mkdtemp(prefix="alegrestack-move-")).resolve()
    worktree = scratch / "checkout"
    try:
        # No checkout hooks: the worktree holds only origin/main and what sync writes.
        git(project, "-c", "core.hooksPath=/dev/null", "worktree", "add", "--quiet", "--detach",
            str(worktree), base)
        # The master clone holds the target: the module's objects come from it, not the network.
        git(worktree, "submodule", "update", "--quiet", "--init", "--reference", str(stack), "--",
            ".alegrestack")
        sync = run([f"{stack}/bin/alegrestack", "sync", str(worktree)])
        if sync.returncode != 0:
            lines = (sync.stderr or sync.stdout).strip().splitlines()
            raise Skip(f"sync stopped: {lines[-1] if lines else f'exit {sync.returncode}'}")
        landed = git(worktree / ".alegrestack", "rev-parse", "HEAD")
        if landed != target:
            raise Skip(f"sync landed on {landed[:7]}, not the master clone's origin/main {target[:7]}; "
                       f"run propagate again")
        git(worktree, "add", "-A")
        tree = git(worktree, "write-tree")
        log = git(stack, "log", "--format=- %s", f"{pin}..{target}")
        git(worktree, "commit", "--quiet", "-m", f"Move AlegreStack to {target[:7]}\n\n{log}\n")
        commit = git(worktree, "rev-parse", "HEAD")
        # The project's commit hooks run here too: push only the commit just made, on origin/main.
        if git(worktree, "rev-parse", f"{commit}^") != base or \
                git(worktree, "rev-parse", f"{commit}^{{tree}}") != tree:
            raise Skip("a commit hook changed the pointer commit, so it was not pushed")
        # A plain push of that exact commit: it fails, and the next run retries, if origin moved.
        push = run(["git", "-C", str(worktree), "push", "--quiet", "origin", f"{commit}:refs/heads/main"])
        if push.returncode != 0:
            lines = (push.stderr or push.stdout).strip().splitlines()
            why = next((line.strip() for line in lines if line.lstrip().startswith(("!", "error:"))),
                       lines[-1].strip() if lines else f"exit {push.returncode}")
            raise Skip(f"the push of the pointer commit was refused, so nothing moved, and the next run "
                       f"tries again ({why})")
    finally:
        run(["git", "-C", str(project), "worktree", "remove", "--force", "--force", str(worktree)])
        shutil.rmtree(scratch, ignore_errors=True)
    return f"moved {pin[:7]} -> {target[:7]} and pushed" + local_update(project, moved=True)


def local_update(project, moved):
    """Fast-forward the user's main checkout to origin/main when nothing there can be lost.

    Return "" when it is at origin/main afterwards or is on another branch and nothing moved,
    else why it was left as it is.
    """
    left = "; the local checkout was left as it is ({})" + (
        ", so session start will say its pin trails" if moved else "")
    if git(project, "branch", "--show-current", check=False) != "main":
        return left.format("not on main") if moved else ""
    try:
        git(project, "fetch", "--quiet", "origin", "main")
        if git(project, "rev-list", "--count", "origin/main..HEAD") != "0":
            return left.format("main has commits origin/main lacks")
        # The paths the fast-forward writes, and the pin, which `submodule update` moves.
        changed = set(git(project, "diff", "--name-only", "--no-renames", "HEAD", "origin/main").splitlines())
        changed.add(".alegrestack")
        touched = sorted(path for path in local_changes(project) if any(
            path == c or path.startswith(c + "/") or c.startswith(path + "/") for c in changed))
        if touched:
            more = " and more" if len(touched) > 3 else ""
            return left.format(f"local changes in {', '.join(touched[:3])}{more}")
        if git(project, "rev-parse", "HEAD") != git(project, "rev-parse", "origin/main"):
            git(project, "merge", "--quiet", "--ff-only", "--no-overwrite-ignore", "origin/main")
        git(project, "submodule", "update", "--quiet", "--", ".alegrestack")
    except Skip as reason:
        return left.format(reason)
    return ""


def local_changes(project):
    """Every path with a change in the checkout, untracked files and the pin's contents included."""
    status = run(["git", "-C", str(project), "status", "--porcelain", "-z", "--untracked-files=all",
                  "--ignore-submodules=none"])
    if status.returncode != 0:
        raise Skip(f"`git status` failed: {status.stderr.strip()}")
    entries, paths = status.stdout.split("\0"), []
    while entries:
        entry = entries.pop(0)
        if len(entry) > 3:
            paths.append(entry[3:].rstrip("/"))
            if entry[0] in "RC" and entries:  # A rename's source follows it.
                paths.append(entries.pop(0))
    return paths


def main_checkout(path):
    """A linked worktree's main checkout, so a session in a ticket worktree moves the right one."""
    common = subprocess.run(["git", "-C", str(path), "rev-parse", "--path-format=absolute",
                             "--git-common-dir"], capture_output=True, text=True).stdout.strip()
    return Path(common[:-len("/.git")]) if common.endswith("/.git") else path


def main():
    stack, registry, *named = sys.argv[1:]
    try:
        target, state = fast_forward(stack)
    except Skip as reason:
        print(f"Master clone {stack}: could not read origin/main, so nothing moved ({reason}).")
        return 1
    print(f"Master clone {stack}: {state}.")
    # The hooks, links and every project's sync run from the master clone's files: only from the
    # published main, never from a branch or local commits.
    if git(stack, "branch", "--show-current", check=False) != "main" or \
            git(stack, "rev-parse", "HEAD", check=False) != target:
        print(f"No project moved and the user-level hooks and links were not refreshed: {stack} is "
              f"not on main at origin/main ({target[:7]}). Put it there and run propagate again.")
        return 1
    failed = 0
    for args in (["hooks", "install"], ["agents", "install"]):
        try:
            result = run([f"{stack}/bin/alegrestack", *args])
        except Skip as reason:
            failed += 1
            print(f"alegrestack {' '.join(args)}: {reason}")
            continue
        failed += result.returncode != 0
        changed = [line for line in result.stdout.splitlines() if "already" not in line]
        if result.returncode or changed or result.stderr.strip():
            print("\n".join(changed + result.stderr.strip().splitlines()))
        if result.returncode:
            print(f"alegrestack {' '.join(args)} failed (exit {result.returncode}).")
    try:
        listed = [line.strip() for line in Path(registry).read_text().splitlines() if line.strip()]
    except OSError:
        listed = []
    projects = [main_checkout(Path(p).resolve()) for p in (named or listed)]
    if not projects:
        print(f"No enrolled projects are registered in {registry}, so none moved. Run "
              f"`alegrestack sync` once in each enrolled project to register it, or name the projects: "
              f"`alegrestack propagate <project> ...`.")
        return 1
    skipped = 0
    for project in dict.fromkeys(projects):
        try:
            print(f"{project}: {move(stack, project, target)}.")
        except Skip as reason:
            skipped += 1
            print(f"{project}: skipped, {reason}.")
    return 1 if skipped or failed else 0


if __name__ == "__main__":
    sys.exit(main())
