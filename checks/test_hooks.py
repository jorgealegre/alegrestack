"""Executable checks for the session hooks and their installer, for both agent programs."""
from contextlib import redirect_stdout
import importlib.machinery
import importlib.util
import io
import json
import os
import re
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / "hooks/alegrestack-hook"
CLI = ROOT / "bin/alegrestack"
GIT = ["git", "-c", "user.name=Check", "-c", "user.email=check@localhost",
       "-c", "init.defaultBranch=main", "-c", "protocol.file.allow=always"]
# A stand-in for gh: answers `gh pr view` from STUB_PR, fails when STUB_FAIL is set, logs its arguments.
GH = textwrap.dedent("""\
    #!/bin/sh
    printf '%s\\n' "$*" >> "$STUB_LOG"
    if [ -n "${STUB_FAIL:-}" ]; then echo 'gh: not logged in' >&2; exit 4; fi
    printf '%s\\n' "$STUB_PR"
""")

# A stand-in for `codex app-server`: lists the hooks in $CODEX_HOME/hooks.json with their trust from
# trust.json beside it, and records config/batchWrite there, as Codex does in config.toml. Like
# Codex 0.174 it names events in camelCase (`preToolUse`), and it also lists a project's hooks file
# holding a copy of the first entry. STUB_CODEX_EMPTY makes it list nothing, STUB_CODEX_DROP leaves
# out the pre-guard entry, and STUB_CODEX_FORGET answers a trust write without keeping it.
CODEX = textwrap.dedent("""\
    #!/usr/bin/env python3
    import json, os, sys
    home = os.environ["CODEX_HOME"]
    hooks_path, trust_path = os.path.join(home, "hooks.json"), os.path.join(home, "trust.json")
    def trust():
        return json.load(open(trust_path)) if os.path.exists(trust_path) else {}
    for line in sys.stdin:
        message = json.loads(line)
        method, ident = message.get("method"), message.get("id")
        if ident is None:
            continue
        result = {}
        if method == "hooks/list":
            listed = []
            for event, groups in json.load(open(hooks_path))["hooks"].items():
                for g, group in enumerate(groups):
                    for h, entry in enumerate(group["hooks"]):
                        key = f"{hooks_path}:{event}:{g}:{h}"
                        current = "sha256:" + json.dumps([event, group], sort_keys=True)
                        known = trust().get(key)
                        listed.append({"key": key, "eventName": event[0].lower() + event[1:],
                                       "command": entry["command"],
                                       "sourcePath": hooks_path, "currentHash": current,
                                       "trustStatus": "trusted" if known == current else "untrusted"})
            if listed:
                project = os.path.join(home, "project/.codex/hooks.json")
                listed.append({**listed[0], "key": project + ":first", "sourcePath": project,
                               "trustStatus": "untrusted"})
            if os.environ.get("STUB_CODEX_EMPTY"):
                listed = []
            if os.environ.get("STUB_CODEX_DROP"):
                listed = [h for h in listed if not h["command"].endswith("pre-guard")]
            result = {"data": [{"hooks": listed}]}
        elif method == "config/batchWrite":
            state = trust()
            for edit in message["params"]["edits"]:
                assert edit["keyPath"] == "hooks.state"
                state.update({k: v["trusted_hash"] for k, v in edit["value"].items()})
            if not os.environ.get("STUB_CODEX_FORGET"):
                json.dump(state, open(trust_path, "w"))
            with open(os.path.join(home, "writes.log"), "a") as log:
                log.write(json.dumps(sorted(message["params"]["edits"][0]["value"])) + chr(10))
        print(json.dumps({"id": ident, "result": result}), flush=True)
""")


def git(directory, *args):
    subprocess.run([*GIT, "-C", str(directory), *args], check=True, capture_output=True)


class Folder(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.tmp = Path(temporary.name).resolve()
        # Keep Git from finding a repository above the scratch folder.
        self.env = {**os.environ, "GIT_CEILING_DIRECTORIES": str(self.tmp.parent),
                    "XDG_CONFIG_HOME": str(self.tmp / "config")}
        self.env.pop("CODEX_HOME", None)
        codex = self.tmp / "stub/codex"
        codex.parent.mkdir()
        codex.write_text(CODEX)
        codex.chmod(0o755)
        self.env["ALEGRESTACK_CODEX"] = str(codex)

    def run_hook(self, command, cwd, stdin="", env=None):
        result = subprocess.run([str(HOOK), command], cwd=cwd, input=stdin, capture_output=True,
                                text=True, env=env or self.env, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def repo(self, name, enrolled=False):
        path = self.tmp / name
        path.mkdir(parents=True)
        git(path, "init", "-q")
        if enrolled:
            (path / "ALEGRESTACK.md").write_text("Tracker: none\n")
        (path / "README").write_text(name)
        git(path, "add", ".")
        git(path, "commit", "-qm", "Start")
        return path


class ProjectDetection(Folder):
    def assert_enrolled(self, output, project, stack=ROOT, page="START.md"):
        lines = output.splitlines()
        self.assertEqual(lines[0], f"ALEGRESTACK={stack}")
        self.assertEqual(lines[1], f"Project settings: {project / 'ALEGRESTACK.md'}")
        self.assertIn((stack / page).read_text().strip(), output)

    def test_normal_repository_uses_the_clone_without_a_module(self):
        project = self.repo("project", enrolled=True)
        (project / "app/deep").mkdir(parents=True)
        output = self.run_hook("session-start", project / "app/deep")
        self.assert_enrolled(output, project)
        self.assertLess(len(output), 10_000)

    def test_project_module_wins_and_stdin_names_the_folder(self):
        project = self.repo("project", enrolled=True)
        module = project / ".alegrestack"
        module.mkdir()
        (module / "START.md").write_text("Pinned start\n")
        output = self.run_hook("session-start", self.tmp, json.dumps({"cwd": str(project)}))
        self.assert_enrolled(output, project, stack=module)

    def test_submodule_and_its_worktree_outside_the_parent(self):
        child = self.repo("child")
        parent = self.repo("parent", enrolled=True)
        git(parent, "submodule", "add", "-q", str(child), "ios")
        git(parent, "commit", "-qm", "Add ios")
        self.assert_enrolled(self.run_hook("session-start", parent / "ios"), parent)
        outside = self.tmp / "worktrees/ios-eng-1"
        git(parent / "ios", "worktree", "add", "-q", "-b", "eng-1", str(outside))
        self.assertTrue((parent / ".git/modules/ios").is_dir())
        self.assert_enrolled(self.run_hook("session-start", outside), parent)

    def test_worktree_of_an_unabsorbed_submodule(self):
        parent = self.repo("parent", enrolled=True)
        git(parent, "clone", "-q", str(self.repo("child")), "ios")
        self.assertTrue((parent / "ios/.git").is_dir())
        outside = self.tmp / "worktrees/ios-eng-2"
        git(parent / "ios", "worktree", "add", "-q", "-b", "eng-2", str(outside))
        self.assert_enrolled(self.run_hook("session-start", outside), parent)

    def test_repository_without_alegrestack(self):
        project = self.repo("plain")
        self.assertEqual(self.run_hook("session-start", project), "")
        self.assertEqual(self.run_hook("subagent-start", project), "")

    def test_old_pin_never_falls_back_to_the_clone(self):
        project = self.repo("project", enrolled=True)
        (project / ".alegrestack/skills/next").mkdir(parents=True)
        (project / ".alegrestack/AGENTS.md").write_text("Old rules\n")
        output = self.run_hook("session-start", project)
        self.assertEqual(len(output.splitlines()), 1)
        self.assertIn("predates START.md", output)
        self.assertIn("alegrestack propagate", output)
        self.assertIn("Migrate existing skills", output)
        self.assertNotIn("ALEGRESTACK=", output)
        self.assertNotIn(str(ROOT), output.split("Migrate")[0])

    def test_outside_git(self):
        folder = self.tmp / "loose"
        folder.mkdir()
        self.assertEqual(self.run_hook("session-start", folder), "")

    def test_subagent_context(self):
        project = self.repo("project", enrolled=True)
        output = json.loads(self.run_hook("subagent-start", project, json.dumps({"cwd": str(project)})))
        specific = output["hookSpecificOutput"]
        self.assertEqual(specific["hookEventName"], "SubagentStart")
        self.assert_enrolled(specific["additionalContext"], project, page="worker.md")

    def test_subagent_in_the_stack_repository_gets_worker(self):
        output = json.loads(self.run_hook("subagent-start", ROOT, json.dumps({"cwd": str(ROOT)})))
        context = output["hookSpecificOutput"]["additionalContext"]
        self.assertTrue(context.startswith(f"ALEGRESTACK={ROOT}\n"))
        self.assertIn((ROOT / "worker.md").read_text().strip(), context)

    def test_a_pin_behind_the_master_clone_says_so(self):
        # A master clone of its own, two commits past the pin, whatever this repository's history.
        stack = self.tmp / "stack"
        git(self.tmp, "init", "-q", "--bare", str(self.tmp / "stack.git"))
        git(self.tmp, "clone", "-q", str(ROOT), str(stack))
        shutil.copy2(HOOK, stack / "hooks/alegrestack-hook")
        pinned = subprocess.run(["git", "-C", str(stack), "rev-parse", "HEAD"], capture_output=True,
                                text=True, check=True).stdout.strip()
        for message in ("One", "Two"):
            git(stack, "commit", "-q", "--allow-empty", "-m", message)
        git(stack, "remote", "set-url", "origin", str(self.tmp / "stack.git"))
        git(stack, "push", "-q", "origin", "HEAD:refs/heads/main")
        git(stack, "fetch", "-q", "origin")
        project = self.repo("project", enrolled=True)
        module = project / ".alegrestack"
        git(self.tmp, "clone", "-q", "--no-checkout", str(stack), str(module))
        git(module, "checkout", "-q", "--detach", pinned)
        hook = lambda: subprocess.run([str(stack / "hooks/alegrestack-hook"), "session-start"], cwd=project,
                                      stdin=subprocess.DEVNULL, capture_output=True, text=True, env=self.env, timeout=60, check=True).stdout
        output = hook()
        self.assertIn("pin is 2 commits behind the published stack", output)
        self.assertIn("alegrestack propagate", output)
        published = subprocess.run(["git", "-C", str(stack), "rev-parse", "HEAD"], capture_output=True,
                                   text=True, check=True).stdout.strip()
        git(module, "fetch", "-q", "origin", published)
        git(module, "checkout", "-q", "--detach", published)
        self.assertNotIn("behind", hook())

    def test_first_prompt_gets_the_intake_line_once(self):
        project = self.repo("project", enrolled=True)
        self.env["XDG_STATE_HOME"] = str(self.tmp / "state")
        event = lambda prompt, session="s1": json.dumps(
            {"cwd": str(project), "session_id": session, "prompt": prompt})
        first = self.run_hook("user-prompt", project, event("fix the login bug"))
        self.assertIn("AlegreStack intake", first)
        self.assertIn(str(ROOT / "skills/next/SKILL.md"), first)
        self.assertIn("name the session now", first)
        self.assertIn(f"also follow {ROOT / 'playbooks/design.md'}", first)
        self.assertEqual(self.run_hook("user-prompt", project, event("and the footer")), "")
        helper = event(f"Read {ROOT}/worker.md before anything else. Review X.", "s2")
        self.assertEqual(self.run_hook("user-prompt", project, helper), "")
        quoted = event("Why does worker.md before anything else. appear in briefs?", "s4")
        self.assertIn("AlegreStack intake", self.run_hook("user-prompt", project, quoted))
        self.env["XDG_STATE_HOME"] = "/dev/null/unwritable"
        self.assertIn("AlegreStack intake", self.run_hook("user-prompt", project, event("again", "s5")))
        outside = self.repo("plain")
        self.assertEqual(self.run_hook("user-prompt", outside, json.dumps(
            {"cwd": str(outside), "session_id": "s3", "prompt": "hi"})), "")

    def test_first_prompt_names_the_baseline_gaps(self):
        project = self.repo("project", enrolled=True)
        self.env["XDG_STATE_HOME"] = str(self.tmp / "state")
        settings = project / "ALEGRESTACK.md"
        original = settings.read_text()
        items = ("Tests on every change", "Linter", "Comment check", "Picture tests", "Real-use check", "Plan gate")

        def told(session, *states, prompt="fix the login bug"):
            lines = "".join(f"- {name}: {state}\n" for name, state in zip(items, states))
            settings.write_text(original + (f"\n## Baseline\n\n{lines}\n## Later\n\n- Linter: missing\n" if states else ""))
            return self.run_hook("user-prompt", project, json.dumps(
                {"cwd": str(project), "session_id": session, "prompt": prompt}))

        self.assertIn("never checked", told("b1"))
        proven = ["`ci.yml`", "`npm run lint`", "not needed: generated code", "`npm run shots`", "`npm run drive`", "`src/`"]
        complete = told("b2", *proven)
        self.assertIn("AlegreStack intake", complete)
        self.assertNotIn("below the stack's baseline", complete)
        for number, state in enumerate(("missing", "Missing (ABC-12)", "**missing**", "missing; `npm test` runs by hand", "",
                                         "none", "<!-- `TODO` -->", "not needed", "soon")):
            with self.subTest(state=state):
                text = told(f"b3{number}", proven[0], state, *proven[2:])
                self.assertIn("below the stack's baseline: Linter", text)
                self.assertNotIn("Picture tests", text)
        self.assertIn("Plan gate (not recorded)", told("b4", *proven[:5]))
        self.assertNotIn("below the stack", told("b6", "`no.comments.sh`", *proven[1:]))
        rows = "".join(f"  * **{name}:** {state}\n" for name, state in zip(items, proven))
        for number, (text, below) in enumerate(((f"## Baseline\n\n{rows}", False),
                                                (f"```md\n## Baseline\n\n{rows}```\n", True),
                                                (f"~~~md\nx\n~~~~\n\n## Baseline\n\n{rows}", False),
                                                (f"~~~md\n## Baseline\n\n{rows}", True),
                                                (f"~~~md\n~~~example\n## Baseline\n\n{rows}~~~\n", True),
                                                (f"<!--\n## Baseline\n{rows}-->\n", True))):
            settings.write_text(f"{original}\n{text}")
            output = self.run_hook("user-prompt", project, json.dumps(
                {"cwd": str(project), "session_id": f"m{number}", "prompt": "fix it"}))
            self.assertEqual("below the stack's baseline" in output, below, text)
        self.assertNotIn("baseline", told("b2", "missing"))
        self.assertEqual(told("b5", "missing", prompt=f"Read {ROOT}/worker.md before anything else. X"), "")
        self.assertEqual(told("b5", "missing", prompt="and the footer"), "")
        (project / ".alegrestack").mkdir()
        unloaded = told("b7", "missing")
        self.assertIn("below the stack's baseline", unloaded)
        self.assertNotIn("AlegreStack intake", unloaded)

    def test_the_template_starts_with_every_baseline_item_missing(self):
        project = self.repo("project", enrolled=True)
        self.env["XDG_STATE_HOME"] = str(self.tmp / "state")
        (project / "ALEGRESTACK.md").write_text((ROOT / "templates/ALEGRESTACK.md").read_text())
        text = self.run_hook("user-prompt", project, json.dumps(
            {"cwd": str(project), "session_id": "t1", "prompt": "add a page"}))
        self.assertEqual(text.count("(missing)"), 6)

    def test_a_new_project_of_jorges_is_pointed_at_onboarding_once(self):
        self.env["XDG_STATE_HOME"] = str(self.tmp / "state")
        self.env["ALEGRESTACK_PROJECTS"] = str(self.tmp)
        plain = self.repo("plain")
        (plain / "src").mkdir()
        fresh = self.tmp / "fresh"
        fresh.mkdir()
        prompt = lambda cwd, session, text="build the shop page": self.run_hook("user-prompt", cwd, json.dumps(
            {"cwd": str(cwd), "session_id": session, "prompt": text}))
        first = prompt(plain / "src", "n1")
        self.assertIn("alegre-onboard", first)
        self.assertEqual(prompt(plain, "n9", f"Read {ROOT}/worker.md before anything else. Review X."), "")
        self.assertEqual(prompt(plain, "n9", "and the footer"), "")
        self.assertIn(str(plain), first)
        self.assertEqual(prompt(plain, "n1", "and the footer"), "")
        self.assertIn("alegre-onboard", prompt(fresh, "n2"))
        self.assertEqual(prompt(plain, "n3", f"Read {ROOT}/worker.md before anything else. Review X."), "")
        self.assertEqual(prompt(self.tmp, "n4"), "")
        self.assertEqual(self.run_hook("session-start", plain), "")
        self.env["ALEGRESTACK_PROJECTS"] = str(self.tmp / "elsewhere")
        self.assertEqual(prompt(plain, "n5"), "")

    def test_compaction_asks_to_rebuild_the_checklist(self):
        project = self.repo("project", enrolled=True)
        compacted = self.run_hook("session-start", project, json.dumps({"cwd": str(project), "source": "compact"}))
        self.assertIn("just compacted", compacted)
        self.assertNotIn("just compacted", self.run_hook("session-start", project))

    def test_start_fits_the_hook_output_cap(self):
        self.assertLess(len((ROOT / "START.md").read_text()), 9_000)


class MergeGate(Folder):
    HEAD = "0123abc"

    def setUp(self):
        super().setUp()
        self.project = self.repo("project", enrolled=True)
        stub = self.tmp / "bin/gh"
        stub.parent.mkdir()
        stub.write_text(GH)
        stub.chmod(0o755)
        self.log = self.tmp / "gh.log"
        self.env.update(PATH=f"{stub.parent}{os.pathsep}{os.environ['PATH']}", STUB_LOG=str(self.log))

    def merge(self, command, comments=(), fail=False, cwd=None):
        self.env["STUB_PR"] = json.dumps({"number": 12, "headRefOid": self.HEAD,
                                          "comments": [{"body": body} for body in comments]})
        if fail:
            self.env["STUB_FAIL"] = "1"
        event = {"cwd": str(cwd or self.project), "tool_name": "Bash", "tool_input": {"command": command}}
        output = self.run_hook("pre-merge", self.tmp, json.dumps(event))
        return json.loads(output)["hookSpecificOutput"] if output else None

    def calls(self):
        return self.log.read_text().splitlines() if self.log.exists() else []

    def test_other_commands_pass_without_gh(self):
        for command in ("git status", "gh pr view 12", "echo gh pr merged", "echo gh pr merge 12",
                        'git commit -m "Guard gh pr merge 12; and gh api -X PUT pulls/1/merge"',
                        "gh api repos/o/r/pulls/12/merge", "gh pr merge-queue 12",
                        "cat > notes.md <<'EOF'\ngh pr merge 12 --squash\nEOF\ngit status"):
            with self.subTest(command=command):
                self.assertIsNone(self.merge(command))
        self.assertEqual(self.calls(), [])

    def test_review_on_the_head_allows(self):
        self.assertIsNone(self.merge(f"gh pr merge 12 --squash --delete-branch --match-head-commit {self.HEAD}",
                                     ["Looks fine", f"AlegreStack review: PASS {self.HEAD}\nNotes"]))
        self.assertEqual(self.calls(), ["pr view 12 --json number,headRefOid,comments"])

    def test_forms_of_a_merge_are_gated(self):
        for command in (f"/opt/homebrew/bin/gh pr merge 12 --match-head-commit={self.HEAD}",
                        f"git fetch\nGH_DEBUG=1 gh pr merge 12 --match-head-commit {self.HEAD}",
                        f"cat <<EOF > x\nnotes\nEOF\ngh pr merge 12 --match-head-commit {self.HEAD}",
                        f"echo ok | env gh pr merge 12 --auto --match-head-commit {self.HEAD}",
                        f"gh api -X PUT repos/{{owner}}/{{repo}}/pulls/12/merge -f sha={self.HEAD}",
                        f"gh api --method=put /repos/o/r/pulls/12/merge -f merge_method=squash -f sha={self.HEAD}"):
            with self.subTest(command=command):
                self.assertIsNone(self.merge(command, [f"AlegreStack review: PASS {self.HEAD}"]))
                decision = self.merge(command)
                self.assertEqual(decision["permissionDecision"], "deny")
                self.assertIn("No review covers the head commit", decision["permissionDecisionReason"])
        self.assertIn("pr view 12 --repo o/r --json number,headRefOid,comments", self.calls())

    def test_a_merge_behind_a_runner_is_gated(self):
        for command in ("timeout 60 gh pr merge 12", f"rtk gh pr merge 12 --match-head-commit {self.HEAD}",
                        "nice -n 5 gh pr merge 12", "sudo -u jorge gh pr merge 12",
                        "if true; then gh pr merge 12; fi"):
            with self.subTest(command=command):
                self.assertIn("No review covers", self.merge(command)["permissionDecisionReason"])
        self.assertIn("xargs", self.merge(
            "echo 12 | xargs gh pr merge", [f"AlegreStack review: PASS {self.HEAD}"])["permissionDecisionReason"])
        passed = [f"AlegreStack review: PASS {self.HEAD}"]
        for runner in ("env -C ../other", "env -C../other", "env --chdir ../other", "env --chdir=../other",
                       "sudo -D ../other", "sudo -D../other", "sudo --chdir ../other",
                       "sudo --chdir=../other", "sudo -u jorge -D ../other"):
            with self.subTest(runner=runner):
                self.assertIn("--repo", self.merge(f"{runner} gh pr merge 12 --match-head-commit {self.HEAD}",
                                                   passed)["permissionDecisionReason"])
        for runner in ("sudo -C 3", "sudo --close-from 3", "sudo --close-from=3", "sudo -C3"):
            with self.subTest(runner=runner):
                self.assertIsNone(self.merge(f"{runner} gh pr merge 12 --match-head-commit {self.HEAD}", passed))

    def test_merge_must_pin_the_reviewed_head(self):
        for command in ("gh pr merge 12 --squash", "gh pr merge 12 --auto --squash",
                        "gh pr merge 12 --match-head-commit 999fff",
                        "gh api -X PUT repos/o/r/pulls/12/merge"):
            with self.subTest(command=command):
                decision = self.merge(command, [f"AlegreStack review: PASS {self.HEAD}"])
                self.assertEqual(decision["permissionDecision"], "deny")
                self.assertIn(self.HEAD, decision["permissionDecisionReason"])
                self.assertIn("Pin the merge to the reviewed head", decision["permissionDecisionReason"])

    def test_disabling_auto_merge_passes(self):
        self.assertIsNone(self.merge("gh pr merge 12 --disable-auto"))
        self.assertEqual(self.calls(), [])

    def test_changed_directory_needs_the_repository(self):
        passed = [f"AlegreStack review: PASS {self.HEAD}"]
        for command in (f"cd ios && gh pr merge 12 --match-head-commit {self.HEAD}",
                        f"(pushd ../other; gh pr merge 12 --match-head-commit {self.HEAD})",
                        f"git -C ios pull && gh pr merge 12 --match-head-commit {self.HEAD}",
                        f"git --git-dir=x/.git fetch; gh pr merge --match-head-commit {self.HEAD}",
                        f"cd ios && gh api -X PUT repos/{{owner}}/{{repo}}/pulls/12/merge -f sha={self.HEAD}"):
            with self.subTest(command=command):
                decision = self.merge(command, passed)
                self.assertEqual(decision["permissionDecision"], "deny")
                self.assertIn("--repo", decision["permissionDecisionReason"])
        self.assertEqual(self.calls(), [])
        url = "https://github.com/owner/ios/pull/12"
        self.assertIsNone(self.merge(f"cd ios && gh pr merge 12 -R owner/ios --match-head-commit {self.HEAD}", passed))
        self.assertIsNone(self.merge(f"cd ios && gh pr merge {url} --match-head-commit {self.HEAD}", passed))
        self.assertEqual(self.calls(), ["pr view 12 --repo owner/ios --json number,headRefOid,comments",
                                        f"pr view {url} --json number,headRefOid,comments"])

    def auto_merge(self, tool_input, comments=()):
        self.env["STUB_PR"] = json.dumps({"number": 12, "headRefOid": self.HEAD,
                                          "comments": [{"body": body} for body in comments]})
        event = {"cwd": str(self.project), "tool_name": "mcp__ccd_pr__set_auto_merge",
                 "tool_input": tool_input}
        output = self.run_hook("pre-merge", self.tmp, json.dumps(event))
        return json.loads(output)["hookSpecificOutput"] if output else None

    def test_desktop_auto_merge_tool(self):
        url = "https://github.com/owner/repo/pull/12"
        self.assertIsNone(self.auto_merge({"enabled": False, "url": url}))
        self.assertEqual(self.calls(), [])
        self.assertIsNone(self.auto_merge({"enabled": True, "url": url},
                                          [f"AlegreStack review: PASS {self.HEAD}"]))
        self.assertEqual(self.calls(), [f"pr view {url} --json number,headRefOid,comments"])
        decision = self.auto_merge({"enabled": True, "url": url}, ["AlegreStack review: PASS 999fff"])
        self.assertIn("No review covers the head commit", decision["permissionDecisionReason"])
        for tool_input in ({"enabled": True}, {"enabled": True, "url": "12"}, {"enabled": True, "number": 12},
                           "odd"):
            with self.subTest(tool_input=tool_input):
                decision = self.auto_merge(tool_input, [f"AlegreStack review: PASS {self.HEAD}"])
                self.assertEqual(decision["permissionDecision"], "deny")

    def tool_merge(self, tool, tool_input, comments=(), cwd=None):
        self.env["STUB_PR"] = json.dumps({"number": 12, "headRefOid": self.HEAD,
                                          "comments": [{"body": body} for body in comments]})
        event = {"cwd": str(cwd or self.project), "tool_name": tool, "tool_input": tool_input}
        output = self.run_hook("pre-merge", self.tmp, json.dumps(event))
        return json.loads(output)["hookSpecificOutput"] if output else None

    def test_every_pull_request_merge_tool_is_gated(self):
        passed = [f"AlegreStack review: PASS {self.HEAD}"]
        for tool, tool_input, view in (
                ("mcp__t3-code__pull_request_merge", {"expectedHeadSha": self.HEAD, "number": 12},
                 "pr view 12 --json number,headRefOid,comments"),
                ("mcp__t3_code__pull_request_merge", {"expectedHeadSha": self.HEAD, "auto": True,
                                                      "repository": "o/r"},
                 "pr view main --repo o/r --json number,headRefOid,comments"),
                ("mcp__github__merge_pull_request", {"owner": "o", "repo": "r", "pullNumber": 12,
                                                     "sha": self.HEAD},
                 "pr view 12 --repo o/r --json number,headRefOid,comments"),
                ("github.mergePullRequest", {"url": "https://github.com/o/r/pull/12",
                                             "expected_head_sha": self.HEAD},
                 "pr view https://github.com/o/r/pull/12 --json number,headRefOid,comments")):
            with self.subTest(tool=tool):
                self.log.unlink(missing_ok=True)
                self.assertIsNone(self.tool_merge(tool, tool_input, passed))
                self.assertEqual(self.calls(), [view])
                self.assertIn("No review covers", self.tool_merge(tool, tool_input)["permissionDecisionReason"])
                moved = {**tool_input, next(k for k in tool_input if "sha" in k.lower()): "999fff"}
                self.assertIn("Pin the merge to the reviewed head",
                              self.tool_merge(tool, moved, passed)["permissionDecisionReason"])

    def test_merge_tool_reads_the_pull_request_from_its_own_fields(self):
        passed = [f"AlegreStack review: PASS {self.HEAD}"]
        tool = "mcp__github__merge_pull_request"
        # A commit message quoting another PR's URL never names the pull request merged.
        self.assertIsNone(self.tool_merge(tool, {
            "pullNumber": 12, "sha": self.HEAD,
            "commit_message": "https://github.com/o/other/pull/99 follow-up"}, passed))
        self.assertEqual(self.calls(), ["pr view 12 --json number,headRefOid,comments"])
        # A passing review is not enough when the merge does not pin a head at all.
        self.assertIn("Pin the merge to the reviewed head", self.tool_merge(
            tool, {"owner": "o", "repo": "r", "pullNumber": 12}, passed)["permissionDecisionReason"])
        # A repository with no number: gh needs a selector, the branch checked out here.
        git(self.project, "checkout", "-q", "--detach")
        self.assertIn("no branch", self.tool_merge(
            "mcp__t3-code__pull_request_merge", {"expectedHeadSha": self.HEAD, "repository": "o/r"},
            passed)["permissionDecisionReason"])

    def test_merge_tool_refusals_and_passes(self):
        passed = [f"AlegreStack review: PASS {self.HEAD}"]
        tool = "mcp__t3-code__pull_request_merge"
        self.assertIn("each layer on its own", self.tool_merge(
            tool, {"expectedHeadSha": self.HEAD, "stack": True}, passed)["permissionDecisionReason"])
        self.assertIn("another machine", self.tool_merge(
            tool, {"expectedHeadSha": self.HEAD, "environmentId": "vps"}, passed)["permissionDecisionReason"])
        for elsewhere in ({"repository": "o/r"}, {"number": 12}):
            with self.subTest(elsewhere=elsewhere):
                self.assertIn("another machine", self.tool_merge(
                    tool, {"expectedHeadSha": self.HEAD, "environmentId": "vps", **elsewhere},
                    passed)["permissionDecisionReason"])
        self.assertIsNone(self.tool_merge(tool, {"expectedHeadSha": self.HEAD, "environmentId": "vps",
                                                 "repository": "o/r", "number": 12}, passed))
        self.assertIsNone(self.tool_merge(tool, {"expectedHeadSha": self.HEAD, "environmentId": "vps",
                                                 "url": "https://github.com/o/r/pull/12"}, passed))
        for other in ("mcp__t3-code__pull_request_read", "mcp__sheets__merge_cells", "git_merge_branch"):
            with self.subTest(other=other):
                self.assertIsNone(self.tool_merge(other, {"number": 12}))

    def test_graphql_merge_is_refused(self):
        for command in ("gh api graphql -f query='mutation { mergePullRequest(input: {}) { clientMutationId } }'",
                        "gh api graphql -F query='mutation{enablePullRequestAutoMerge(input:{}){clientMutationId}}'",
                        "cat request.json | gh api graphql --input -"):
            with self.subTest(command=command):
                decision = self.merge(command, [f"AlegreStack review: PASS {self.HEAD}"])
                self.assertIn("GraphQL", decision["permissionDecisionReason"])
        (self.project / "merge.graphql").write_text("mutation { mergePullRequest(input: {}) { clientMutationId } }")
        (self.project / "viewer.graphql").write_text("{ viewer { login } }")
        for command in ("gh api graphql -f query='mutation { enqueuePullRequest(input: {}) { clientMutationId } }'",
                        "gh api graphql -F query=@merge.graphql", "gh api graphql --field query=@merge.graphql",
                        "gh api graphql --input merge.graphql"):
            with self.subTest(command=command):
                decision = self.merge(command, [f"AlegreStack review: PASS {self.HEAD}"])
                self.assertIn("GraphQL", decision["permissionDecisionReason"])
        self.assertIsNone(self.merge("gh api graphql -f query='{ viewer { login } }'"))
        self.assertIsNone(self.merge("gh api graphql -F query=@viewer.graphql"))

    def test_graphql_query_file_is_read_once_and_only_when_regular(self):
        # A FIFO (or a device) would block the hook or never end: it is not read.
        os.mkfifo(self.project / "pipe.graphql")
        event = {"cwd": str(self.project), "tool_name": "Bash",
                 "tool_input": {"command": "gh api graphql --input pipe.graphql"}}
        result = subprocess.run([str(HOOK), "pre-merge"], cwd=self.tmp, input=json.dumps(event),
                                capture_output=True, text=True, env=self.env, timeout=10)
        self.assertEqual((result.returncode, result.stdout), (0, ""), result.stderr)
        (self.project / "merge.graphql").write_text("mutation { mergePullRequest(input: {}) { id } }")
        module, reads, original = load_hook(), [], Path.read_text

        def counting(path, *args, **kwargs):
            if path.name == "merge.graphql":
                reads.append(path)
            return original(path, *args, **kwargs)
        event["tool_input"]["command"] = "gh api graphql -F query=@merge.graphql --input ./merge.graphql"
        with mock.patch.dict(os.environ, self.env), mock.patch.object(Path, "read_text", counting), \
                redirect_stdout(io.StringIO()) as out:
            module.pre_merge(event)
        self.assertIn("GraphQL", out.getvalue())
        self.assertEqual(len(reads), 1)

    def test_a_merge_on_another_machine_is_refused_outside_a_project(self):
        registry = self.tmp / "config/alegrestack/projects"
        registry.parent.mkdir(parents=True)
        registry.write_text(f"{self.project}\n")
        decision = self.tool_merge("mcp__t3-code__pull_request_merge",
                                   {"expectedHeadSha": self.HEAD, "number": 12, "environmentId": "vps"},
                                   cwd=self.repo("plain"))
        self.assertIn("another machine", decision["permissionDecisionReason"])

    def test_a_merge_naming_an_enrolled_repository_is_gated_anywhere(self):
        git(self.project, "remote", "add", "origin", "git@github.com:Owner/Shop.git")
        registry = self.tmp / "config/alegrestack/projects"
        registry.parent.mkdir(parents=True)
        registry.write_text(f"{self.project}\n")
        plain = self.repo("plain")
        for command in ("gh pr merge 12 --repo owner/shop --squash",
                        "gh pr merge https://github.com/owner/shop/pull/12",
                        "gh pr merge 12 --repo github.com/Owner/Shop",
                        "GH_REPO=https://github.com/owner/shop gh pr merge 12"):
            with self.subTest(command=command):
                self.assertIn("No review covers", self.merge(command, cwd=plain)["permissionDecisionReason"])
        self.assertIn("No review covers", self.tool_merge(
            "mcp__t3-code__pull_request_merge", {"expectedHeadSha": self.HEAD, "repository": "owner/shop",
                                                 "number": 12}, cwd=plain)["permissionDecisionReason"])
        self.log.unlink(missing_ok=True)
        # A merge after a cd may run in an enrolled project: only the repository can say it does not.
        for command in (f"cd {self.project} && gh pr merge 12", f"env -C {self.project} gh pr merge 12"):
            with self.subTest(command=command):
                self.assertIn("--repo", self.merge(command, cwd=plain)["permissionDecisionReason"])
        # A GraphQL merge names its PR by node id: the repository is unknown, so it is refused.
        self.assertIn("GraphQL", self.merge(
            "gh api graphql -f query='mutation { mergePullRequest(input: {}) { clientMutationId } }'",
            cwd=plain)["permissionDecisionReason"])
        self.assertIsNone(self.merge("gh pr merge 12 --repo owner/elsewhere", cwd=plain))
        self.assertIsNone(self.merge("cd ../elsewhere && gh pr merge 12 --repo owner/elsewhere", cwd=plain))
        self.assertIsNone(self.merge("gh pr merge 12", cwd=plain))
        self.assertEqual(self.calls(), [])

    def test_missing_or_stale_review_denies(self):
        for comments in ([], ["AlegreStack review: PASS 999fff"],
                         [f"Summary\nAlegreStack review: PASS {self.HEAD}"],
                         [f"AlegreStack review: PASS {self.HEAD} and more"]):
            with self.subTest(comments=comments):
                decision = self.merge(f"gh pr merge 12 --squash --match-head-commit {self.HEAD}", comments)
                self.assertEqual(decision["permissionDecision"], "deny")
                self.assertIn("No review covers the head commit", decision["permissionDecisionReason"])
                self.assertIn(self.HEAD, decision["permissionDecisionReason"])
                self.assertIn("the session", decision["permissionDecisionReason"])

    def test_gh_failure_denies(self):
        decision = self.merge("gh pr merge 12", fail=True)
        self.assertEqual(decision["permissionDecision"], "deny")
        self.assertIn("not logged in", decision["permissionDecisionReason"])

    def test_projects_without_alegrestack_are_not_gated(self):
        plain = self.repo("plain")
        self.assertIsNone(self.merge("gh pr merge 12", cwd=plain))
        self.assertIsNone(self.merge(f"cd {self.project} && gh pr merge 12", cwd=plain))
        self.assertIsNone(self.merge(
            "gh api graphql -f query='mutation { mergePullRequest(input: {}) { clientMutationId } }'", cwd=plain))
        self.assertEqual(self.calls(), [])


def load_hook():
    sys.dont_write_bytecode = True  # Never write a cache into the checkout.
    loader = importlib.machinery.SourceFileLoader("alegrestack_hook", str(HOOK))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


class Guards(Folder):
    def guard(self, tool, tool_input, cwd=None, **extra):
        event = {"cwd": str(cwd or self.tmp), "tool_name": tool, "tool_input": tool_input, **extra}
        output = self.run_hook("pre-guard", self.tmp, json.dumps(event))
        return json.loads(output)["hookSpecificOutput"] if output else None

    def assert_denied(self, decision, *phrases):
        self.assertIsNotNone(decision)
        self.assertEqual(decision["permissionDecision"], "deny")
        for phrase in phrases:
            self.assertIn(phrase, decision["permissionDecisionReason"])

    def test_a_long_sleep_is_refused(self):
        for command in ("sleep 60", "sleep 2m", "until curl -s localhost; do sleep 45; done",
                        "cd x && sleep 30 && gh run view", "timeout 900 sleep 180", "sleep infinity"):
            self.assert_denied(self.guard("Bash", {"command": command}), "waits blind", "wait or monitor tool")

    def test_a_long_sleep_inside_another_command_is_refused(self):
        for command in ("ssh host 'systemctl restart x; sleep 60; systemctl status x'",
                        "ssh -p 2222 -o BatchMode=yes host \"sleep 40 && journalctl -u x\"",
                        "bash -c 'make up; sleep 45; curl -s localhost'", "sh -c \"sleep 1m\"",
                        "python3 -c \"import time; time.sleep(55); print(1)\"",
                        "python3 - <<'EOF'\nimport time\ntime.sleep(55)\nEOF",
                        "cd x && python3 <<EOF\nimport asyncio\nasyncio.run(asyncio.sleep(120))\nEOF",
                        "cat <<'TEXT' > notes.txt; python3 - <<'PY'\nprint(1)\nTEXT\ntime.sleep(60)\nPY",
                        "for i in 1 2; do sleep 45; done"):
            with self.subTest(command=command):
                self.assert_denied(self.guard("Bash", {"command": command}), "waits blind", "wait or monitor tool")

    def test_a_polling_loop_is_refused(self):
        for command in ("until curl -s localhost; do sleep 5; done", "while true; do gh run view; sleep 2; done",
                        "while sleep 5; do date; done",
                        "ssh host 'until systemctl is-active x; do sleep 3; done'",
                        "bash -c 'while ! test -f done.txt; do sleep 1; done'",
                        "cd x\nwhile pgrep make\ndo\n  sleep 4\ndone",
                        "until curl -s x; do bash -c 'sleep 1'; done", "while true; do ssh host 'sleep 2'; done",
                        "for i in 1 2; do while pgrep x; do sleep 1; done; done",
                        "while true; do for f in a b; do echo $f; done; sleep 1; done",
                        "for i in $(seq 1 30); do curl -sf http://localhost:3000 >/dev/null && break; sleep 1; done",
                        "for i in 1 2 3; do curl -s x && break; sleep 1; done",
                        "for i in 1 2; do sleep 1; if curl -s x; then exit 0; fi; done",
                        "ssh host 'for i in 1 2 3; do sleep 2; pgrep x || break; done'",
                        "bash -c 'for i in $(seq 10); do curl -s x && return; sleep 1; done'",
                        "for i in 1 2; do case \"$i\" in a) echo A;; done) echo B;; esac; curl -s x && break; sleep 1; done",
                        "for i in 1 2; do (curl -s x) && break; sleep 1; done",
                        "for i in 1 2; do check && break; bash -c 'sleep 1'; done",
                        "for i in 1 2; do ssh host 'sleep 1'; check || exit 1; done",
                        "python3 -c 'import time\nwhile not ready(): time.sleep(1)'",
                        "python3 - <<'PY'\nimport time\nwhile True:\n    if done(): break\n    time.sleep(interval)\nPY"):
            with self.subTest(command=command):
                self.assert_denied(self.guard("Bash", {"command": command}), "in a loop", "wait or monitor tool")

    def test_a_short_pause_or_an_unknown_duration_is_allowed(self):
        for command in ("sleep 2", "sleep 0.5 && curl -s localhost", "sleep \"$DELAY\"",
                        "echo sleep 600", "git commit -m 'sleep 120'", "sleep 29 2>/dev/null",
                        "echo '&&' sleep 60", "ssh host 'sleep 5; uptime'", "bash -c 'sleep 2 && ls'",
                        "git commit -m 'use time.sleep(60) here'", "echo 'python3 -c \"time.sleep(60)\"'",
                        "python3 -c 'import time; time.sleep(2)'", "python3 scripts/poll.py --every 60",
                        "git commit -F - <<'EOF'\nNever time.sleep(60); never while x; do sleep 5; done.\nEOF",
                        "for f in *.md; do wc -l $f; done", "git commit -m 'while x; do sleep 5; done'",
                        "ssh host \"sleep $DELAY\"", "git commit -m \"Document \\$(sleep 60) syntax\"",
                        "git commit -m \"Document \\`sleep 60\\` syntax\"",
                        "python3 -c 'print(\"time.sleep(60)\")'", "python3 -c 'x = 1  # time.sleep(60)'",
                        "cat <<'TEXT' > notes.txt; python3 - <<'PY'\ntime.sleep(60)\nTEXT\nprint(1)\nPY",
                        "for f in *.md; do wc -l \"$f\"; sleep .1; done", "bash -n -c 'sleep 60'",
                        "ssh -G -F /dev/null host 'sleep 60'", "for f in *.png; do upload \"$f\"; sleep 1; done",
                        "for i in 1 2 3; do curl -s x && break; done", "for f in a b; do sleep 1; done; curl x || exit 1",
                        "for i in 1 2; do for j in 1 2; do curl x && break; done; sleep 1; done",
                        "for i in 1 2; do case \"$i\" in a) echo A;; break) echo B;; esac; sleep 1; done",
                        "for i in 1 2; do (exit 0); sleep 1; done", "for i in 1 2; do printf '%s\\n' ';' break; sleep 1; done",
                        "for h in a b c; do ping -c1 \"$h\" && break; sleep 1; done",  # A list, not a count.
                        "for i in 1 2; do echo x \\; exit; sleep 1; done", "for i in 1 2; do echo \"$(exit 1)\"; sleep 1; done",
                        "git commit -m 'Document '\"'\"'$(sleep 60)'\"'\"' syntax'", "echo hello # example: $(sleep 60)",
                        "python3 --version <<'EOF'\nimport time\ntime.sleep(60)\nEOF", "bash -n <<'EOF'\nsleep 60\nEOF",
                        "python3 -c 'def f(x): return x\ny = f(1)" + ".x" * 1000 + "\nprint(\"sleep\")'",
                        "python3 -c 'import time\nfor i in range(3): time.sleep(1)'"):
            self.assertIsNone(self.guard("Bash", {"command": command}), command)

    def test_a_codex_session_running_session_cost_gets_its_own_command(self):
        codex = {"turn_id": "t1", "session_id": "01a2-codex"}
        for command in ("~/.claude/bin/session-cost", "session-cost ''", "cd x && session-cost",
                        "python3 ~/.claude/bin/session-cost abc"):
            with self.subTest(command=command):
                self.assert_denied(self.guard("Bash", {"command": command}, **codex),
                                   "`alegrestack cost 01a2-codex`")
        for command, extra in (("~/.claude/bin/session-cost", {"session_id": "claude-1"}),
                               ("echo session-cost", codex), ("git commit -m 'run session-cost'", codex),
                               ("python3 --version session-cost", codex)):
            with self.subTest(command=command):
                self.assertIsNone(self.guard("Bash", {"command": command}, **extra))

    def rollout(self, session, *records):
        folder = self.tmp / "codex-home/sessions/2026/12/19"
        folder.mkdir(parents=True, exist_ok=True)
        lines = [json.dumps(record) for record in records] + ["not json"]
        (folder / f"rollout-2026-12-19T20-07-14-{session}.jsonl").write_text("\n".join(lines) + "\n")

    def cost(self, session):
        return subprocess.run([str(CLI), "cost", session], cwd=self.tmp, capture_output=True, text=True,
                              env={**self.env, "CODEX_HOME": str(self.tmp / "codex-home")}, timeout=60)

    def test_cost_reads_a_codex_rollout(self):
        def tokens(total, cached, output, last):
            return {"type": "event_msg", "payload": {"type": "token_count", "info": {
                "total_token_usage": {"total_tokens": total, "cached_input_tokens": cached, "output_tokens": output},
                "last_token_usage": {"input_tokens": 0, "total_tokens": last}}}}
        def call(name):
            return {"type": "response_item", "payload": {"type": "function_call", "name": name}}
        self.rollout("abc-1", tokens(25_000, 0, 200, 24_000), call("spawn_agent"), call("delegate_task"),
                     call("exec_command"), {"type": "event_msg", "payload": {"type": "token_count", "info": None}},
                     ["token_count"], "token_count",
                     tokens(3_400_000, 2_900_000, 40_000, 310_000), tokens(3_600_000, 3_000_000, 42_000, 150_000),
                     {"type": "event_msg", "payload": {"type": "token_count", "info": {
                         "total_token_usage": [1], "last_token_usage": [1]}}})
        result = self.cost("abc-1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(),
                         "Spent 3.6M tokens: 3.0M cached input, 42k output; 2 helper starts. "
                         "Context: peak 310k, start 24k.")

    def test_cost_without_a_rollout_fails_cleanly(self):
        self.rollout("abc-1")
        for session in ("abc-2", ""):
            with self.subTest(session=session):
                result = self.cost(session)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, "")
                self.assertIn(f"no Codex rollout for session {session}", result.stderr)
                self.assertNotIn("Traceback", result.stderr)

    def test_agent_on_the_tier_above_opus_is_refused(self):
        for tool, model in (("Agent", "fable"), ("Agent", "Fable"), ("Task", "fable"),
                            ("Agent", "claude-fable-5")):
            with self.subTest(tool=tool, model=model):
                self.assert_denied(self.guard(tool, {"prompt": "x", "model": model}),
                                   "Opus or smaller", "subagent_type", "alegre-scout")

    def test_every_helper_launch_is_checked(self):
        self.assert_denied(self.guard("collaborationspawn_agent", {"message": "x", "model": "claude-fable-5"}),
                           "Opus or smaller")
        self.assert_denied(self.guard("spawn_agent", {"message": "x", "model": "fable"}), "Opus or smaller")
        self.assert_denied(self.guard("mcp__t3-code__delegate_task",
                                      {"task": "x", "target": {"model": "claude-fable-5-2"}}), "Opus or smaller")
        for tool, tool_input in (("collaborationspawn_agent", {"message": "x", "fork_turns": "none", "model": "gpt-6.2-sol"}),
                                 ("mcp__t3-code__delegate_task", {"task": "x", "target": {"model": "gpt-6"}}),
                                 ("collaborationwait_agent", {"model": "fable"})):
            with self.subTest(tool=tool):
                self.assertIsNone(self.guard(tool, tool_input))

    def test_helpers_cannot_silently_inherit_astra(self):
        for tool, args in (
            ("spawn_agent", {"message": "Read history"}),
            ("spawn_agent", {"agent_type": "default", "fork_turns": "none"}),
            ("mcp__t3_code__delegate_task", {"task": "Compare designs"}),
        ):
            with self.subTest(tool=tool, args=args):
                self.assert_denied(self.guard(tool, args), "Sol")
        self.assertIsNone(self.guard("spawn_agent", {"agent_type": "alegre-scout"}))
        self.assertIsNone(self.guard("spawn_agent", {"fork_turns": "none", "model": "gpt-6.2-sol"}))

    def test_a_lead_starts_astra_by_name_and_a_helper_does_not(self):
        self.env["XDG_STATE_HOME"] = str(self.tmp / "state")
        launches = (("spawn_agent", {"agent_type": "alegre-scout", "model": "gpt-6.2-astra"}),
                    ("mcp__t3_code__delegate_task", {"target": {"model": "gpt-6.2-astra"}}))
        event = {"cwd": str(self.tmp), "session_id": "helper",
                 "prompt": "Read /stack/worker.md before anything else.\nRun the review on Astra."}
        self.assertEqual(self.run_hook("user-prompt", self.tmp, json.dumps(event)), "")
        for launch in launches:
            for _ in range(2):  # Not a one-time grant.
                self.assertIsNone(self.guard(*launch, session_id="lead"))
            self.assert_denied(self.guard(*launch, session_id="helper"), "Only a lead session", "gpt-6.2-astra")
            self.assert_denied(self.guard(*launch, session_id="lead", agent_id="a1"), "Only a lead session")
        self.assert_denied(self.guard("Agent", {"prompt": "x", "model": "claude-fable-5"}, session_id="lead"),
                           "Opus or smaller")

    def test_agent_on_opus_or_a_type_passes(self):
        for tool_input in ({"prompt": "x"}, {"prompt": "x", "model": "opus"},
                           {"prompt": "x", "model": "sonnet"}, {"prompt": "x", "model": None},
                           {"prompt": "x", "subagent_type": "alegre-worker"}):
            with self.subTest(tool_input=tool_input):
                self.assertIsNone(self.guard("Agent", tool_input))
        self.assertIsNone(self.guard("Read", {"model": "fable"}))

    def test_push_that_skips_hooks_is_refused(self):
        for command in ("git push --no-verify", "git push --no-verify origin HEAD",
                        "git push origin main --no-veri", "/usr/bin/git push -u origin x --no-verify",
                        "git -c core.hooksPath=/dev/null push", "git -c CORE.HOOKSPATH= push origin",
                        "git --config-env=core.hooksPath=EMPTY push",
                        "LEFTHOOK=0 git push", "env LEFTHOOK=0 git push", "env -u X LEFTHOOK=false git push",
                        "LEFTHOOK_EXCLUDE=battery git push origin HEAD", "HUSKY=0 git push",
                        "export LEFTHOOK=0 && git push", "LEFTHOOK=0; git push",
                        "git status && git push --no-verify", "cd ios && git -C . push --no-verify",
                        "(git fetch; git push --no-verify)", "git add . | true; git push --no-verify",
                        "bash -c 'git push --no-verify'", "sh -lc \"cd x && LEFTHOOK=0 git push\"",
                        "zsh -c 'bash -c \"git push --no-verify\"'", "eval git push --no-verify",
                        "GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.hooksPath GIT_CONFIG_VALUE_0=/dev/null git push",
                        "git push --verify --no-verify"):
            with self.subTest(command=command):
                self.assert_denied(self.guard("Bash", {"command": command}), "skips git's hooks",
                                   "ALEGRESTACK.md")

    def test_push_behind_a_runner_or_in_nested_text_is_refused(self):
        for command in ("timeout 900 git push --no-verify", "timeout -k 5 --signal=KILL 900 git push --no-verify",
                        "nice git push --no-verify", "nice -n 10 git push --no-verify",
                        "sudo -u jorge git push --no-verify", "sudo LEFTHOOK=0 git push",
                        "git branch | xargs git push --no-verify", "xargs -n 1 git push origin --no-verify",
                        "echo --no-verify | xargs git push origin", "rtk git push --no-verify",
                        "rtk err git push --no-verify", "rtk run 'git push --no-verify'",
                        "timeout 60 rtk git -c core.hooksPath=/dev/null push",
                        "echo `git push --no-verify`", 'echo "$(git push --no-verify)"',
                        "git submodule foreach 'git push --no-verify'",
                        "git submodule foreach --recursive git push --no-verify",
                        "git config core.hooksPath /dev/null && git push",
                        "git config --local core.hooksPath .none; timeout 60 git push origin HEAD",
                        "git -c core.hooksPath=.nohooks push", "LEFTHOOK=0 git push",
                        "timeout 900 env LEFTHOOK=0 git push", "export LEFTHOOK=0 && bash -c 'git push'",
                        "bash <<EOF\ngit push --no-verify\nEOF", "sh -s <<'EOF'\nLEFTHOOK=0 git push\nEOF",
                        "echo 'git push --no-verify' | bash",
                        "for r in a b; do git push --no-verify $r; done",
                        "if true; then git push --no-verify; fi", "{ git push --no-verify; }",
                        "! git push --no-verify", "caffeinate -i git push --no-verify",
                        "stdbuf -oL git push --no-verify", "stdbuf -o L git push --no-verify",
                        "git config core.hooksPath /dev/null", "git config core.hooksPath ''"):
            with self.subTest(command=command):
                self.assert_denied(self.guard("Bash", {"command": command}), "skips git's hooks")

    def test_fork_agent_is_refused(self):
        for tool, kind in (("Agent", "fork"), ("Task", "Fork")):
            with self.subTest(tool=tool):
                self.assert_denied(self.guard(tool, {"prompt": "x", "subagent_type": kind}),
                                   "lead session's model", "alegre-worker")
        self.assertIsNone(self.guard("Agent", {"prompt": "x", "subagent_type": "alegre-scout"}))

    def test_other_pushes_and_commands_pass(self):
        for command in ("git push", "git push -u origin by-construction", "git push -n origin main",
                        "git push --no-verify --verify", "git push origin -- --no-verify",
                        "git commit --no-verify -m wip", "git commit -n -m wip",
                        "git -c user.name=x push origin main", "LEFTHOOK=1 git push",
                        'git commit -m "never git push --no-verify"', "echo git push --no-verify",
                        "cat > notes.md <<'EOF'\ngit push --no-verify\nEOF\ngit status",
                        "bash scripts/push.sh --no-verify", "gh pr create --fill",
                        "timeout 900 git push", "rtk git push origin HEAD", "nice -n 5 git push",
                        "caffeinate -i git push origin HEAD", "git config core.hooksPath .githooks",
                        "for r in a b; do git -C $r push; done",
                        "git config --get core.hooksPath && git push", "git config core.hooksPath",
                        "git submodule foreach 'git push'", "echo `git rev-parse HEAD`",
                        "git commit -m 'never `git push --no-verify`'",
                        "git commit -F - <<'EOF'\nNever git push --no-verify; never LEFTHOOK=0.\nEOF\ngit push",
                        'git commit -m "$(cat <<\'EOF\'\nno git push --no-verify\nEOF\n)" && git push',
                        "bash <<EOF\ngit push\nEOF", "git branch | xargs -n 1 echo"):
            with self.subTest(command=command):
                self.assertIsNone(self.guard("Bash", {"command": command}))

    def test_guard_failure_allows_with_one_warning(self):
        hook = load_hook()
        event = {"tool_name": "Bash", "tool_input": {"command": "git push --no-verify"}}
        out = io.StringIO()
        with mock.patch.object(hook, "hookless_push", side_effect=RuntimeError("boom")), \
                mock.patch.object(sys, "argv", [str(HOOK), "pre-guard"]), \
                mock.patch.object(sys, "stdin", io.StringIO(json.dumps(event))), redirect_stdout(out):
            self.assertEqual(hook.main(), 0)
        output = json.loads(out.getvalue())
        self.assertNotIn("hookSpecificOutput", output)
        self.assertEqual(len(output["systemMessage"].splitlines()), 1)
        self.assertIn("boom", output["systemMessage"])





class StageGate(Folder):
    """next's order as a check: a lead session's source edit, building helper or launch of the
    other vendor waits for the stages its ticket's size needs; the hook records them itself."""

    TWIN_REFS = ("--opus-proposal", "evidence/opus-proposal.md", "--sol-proposal", "evidence/sol-proposal.md",
                 "--opus-critique", "evidence/opus-critique.md", "--sol-critique", "evidence/sol-critique.md")

    ANSWERS = ("--answers", "Jorge's reply in the ticket's comments")

    def setUp(self):
        super().setUp()
        self.env["XDG_STATE_HOME"] = str(self.tmp / "state")
        self.project = self.repo("project", enrolled=True)
        (self.project / "ALEGRESTACK.md").write_text(
            "Tracker: none\n\n**Gate paths:** `ts/src`, `schema.sql`, `scripts/`\n")
        git(self.project, "commit", "-qam", "Gate")

    def call(self, tool, tool_input, cwd=None, env=None, **extra):
        event = {"cwd": str(cwd or self.project), "tool_name": tool, "tool_input": tool_input,
                 "session_id": "lead", **extra}
        output = self.run_hook("pre-guard", self.project, json.dumps(event), env=env)
        return json.loads(output)["hookSpecificOutput"]["permissionDecisionReason"] if output else None

    def stage(self, *args, ok=True, cwd=None, **extra):
        reply = self.call("Bash", {"command": shlex.join(["alegrestack", "stage", *args])}, cwd=cwd, **extra)
        self.assertIsNotNone(reply)
        self.assertEqual(reply.startswith("AlegreStack re"), ok, reply)
        return reply

    def edit(self, path="ts/src/app.tsx", root=None, **extra):
        return self.call("Edit", {"file_path": str((root or self.project) / path), "old_string": "a",
                                  "new_string": "b"}, cwd=root, **extra)

    def cli(self, cwd):
        return subprocess.run([str(CLI), "stage", "ENG-1", "grilled"], cwd=cwd, capture_output=True,
                              text=True, env=self.env, timeout=60)

    def test_no_ticket_refuses_and_the_command_explains_itself(self):
        reason = self.edit()
        self.assertIn("ts/src/app.tsx is the project's source", reason)
        self.assertIn("alegrestack stage <ticket> intake --size Tiny|Small|Normal|Risky", reason)
        self.assertIn("No ticket in progress", self.stage())
        for wrapped in ("cd . && alegrestack stage X-1 grilled", "env -C /tmp alegrestack stage X-1 grilled",
                        "FOO=1 alegrestack stage X-1 grilled", "timeout 5 alegrestack stage X-1 grilled"):
            with self.subTest(wrapped=wrapped):
                self.assertIn("on its own, with no `cd`, runner or variable", self.call("Bash", {"command": wrapped}))
        gone = self.call("Bash", {"command": "alegrestack stage X-1 done"}, cwd=self.tmp / "removed-worktree")
        self.assertIn("this session's folder no longer exists", gone)
        missed = self.cli(self.project)
        self.assertEqual(missed.returncode, 1)
        self.assertIn("did not see this command", missed.stderr)
        for folder in (ROOT, self.repo("plain", enrolled=True)):
            with self.subTest(folder=folder):
                self.assertIsNone(self.call("Bash", {"command": "alegrestack stage X-1 grilled"}, cwd=folder))
                self.assertIn("does not gate source edits", self.cli(folder).stdout)

    def test_risky_order_then_close_and_a_fresh_reopen(self):
        self.assertIn("this is the result, not a refusal", self.stage("ENG-460", "intake", "--size", "Risky"))
        reason = self.edit()
        self.assertIn("ENG-460 (Risky) has not recorded grilled and twinned and challenged", reason)
        self.assertIn('`alegrestack stage ENG-460 grilled --answers "<where the answers are>"`', reason)
        self.assertIn('`alegrestack stage ENG-460 waived --by jorge --why "<what he said>"`', reason)
        self.assertIn("The grilling comes first", self.stage("ENG-460", "twinned", ok=False))
        self.stage("ENG-460", "grilled", *self.ANSWERS)
        self.assertIn("runs as twins before the challenge", self.stage("ENG-460", "challenged", ok=False))
        self.assertIn("has not recorded twinned and challenged", self.edit("schema.sql"))
        self.stage("ENG-460", "twinned", *self.TWIN_REFS)
        self.assertIn("source edits wait for challenged", self.stage())
        self.stage("ENG-460", "challenged")
        self.assertIsNone(self.edit())
        self.stage("ENG-460", "done")
        self.assertIn("no ticket in progress", self.edit())
        self.stage("ENG-460", "intake", "--size", "Risky")  # A reopen inherits nothing.
        self.assertIn("has not recorded grilled and twinned and challenged", self.edit())

    def test_grilled_records_where_jorges_answers_are(self):
        self.stage("ENG-21", "intake", "--size", "Small")
        for args in ((), ("--answers", ""), ("--answers", "  "), ("--answers",), ("--why", "obvious"),
                     ("--answers", "--why"), ("--answers", " --size ")):
            with self.subTest(args=args):
                reason = self.stage("ENG-21", "grilled", *args, ok=False)
                self.assertIn('--answers "<where the answers are>"', reason)
                self.assertIn('waived --by jorge --why "<his words>"', reason)
                self.assertIn("has not recorded grilled", self.edit())
        self.stage("ENG-21", "grilled", "--answers", "https://tracker.test/ENG-21#comment-3")
        run = json.loads((self.project / ".git/alegrestack/runs/lead.json").read_text())
        self.assertEqual(run["stages"]["grilled"]["answers"], "https://tracker.test/ENG-21#comment-3")
        self.assertIsNone(self.edit())

    def test_twinned_requires_four_distinct_references_or_an_explicit_reason(self):
        self.stage("ENG-17", "intake", "--size", "Risky")
        self.stage("ENG-17", "grilled", *self.ANSWERS)
        reason = self.edit()
        for flag in self.TWIN_REFS[::2]:
            self.assertIn(flag, reason)
        for args in ((), self.TWIN_REFS[:-2], (*self.TWIN_REFS[:-1], " "),
                     (*self.TWIN_REFS[:-1], f" {self.TWIN_REFS[1]} "),
                     ("--no-twins", "--opus-proposal"),
                     ("--no-twins", " "), (*self.TWIN_REFS, "--no-twins", "one answer")):
            with self.subTest(args=args):
                self.assertIn("four distinct", self.stage("ENG-17", "twinned", *args, ok=False))
                self.assertIn("has not recorded twinned and challenged", self.edit())
        self.stage("ENG-17", "challenged", *self.TWIN_REFS, ok=False)

    def test_existing_bare_twinned_record_does_not_open_the_gate(self):
        self.stage("ENG-18", "intake", "--size", "Risky")
        self.stage("ENG-18", "grilled", *self.ANSWERS)
        record = self.project / ".git/alegrestack/runs/lead.json"
        run = json.loads(record.read_text())
        for fields in ({}, {"no_twins": " "}, {"opus_proposal": "one proposal"}):
            with self.subTest(fields=fields):
                run["stages"]["twinned"] = {"at": "2026-12-09T14:00:00Z", "size": "Risky", **fields}
                record.write_text(json.dumps(run))
                self.assertIn("source edits wait for twinned and challenged", self.stage())
                self.stage("ENG-18", "challenged", ok=False)
        self.stage("ENG-18", "twinned", *self.TWIN_REFS)
        self.stage("ENG-18", "challenged")
        self.assertIsNone(self.edit())

    def test_twins_command_checks_evidence_without_a_project(self):
        for args, status in ((self.TWIN_REFS, 0), (("--no-twins", "one answer"), 0),
                             ((), 2), (self.TWIN_REFS[:-2], 2),
                             ((*self.TWIN_REFS[:-1], self.TWIN_REFS[1]), 2)):
            with self.subTest(args=args):
                reply = subprocess.run([str(CLI), "twins", *args], cwd=self.tmp, capture_output=True,
                                       text=True, env=self.env, timeout=60)
                self.assertEqual(reply.returncode, status, reply.stderr)
                if status:
                    self.assertIn("four distinct", reply.stderr)

    def test_sizes_the_no_twins_reason_and_a_resize_up(self):
        self.stage("ENG-1", "intake", "--size", "tiny")
        self.assertIsNone(self.edit())
        self.assertIn("ENG-1 was in progress for this session; ENG-2 replaces it",
                      self.stage("ENG-2", "intake", "--size", "Small"))
        self.assertIn("has not recorded grilled at that size", self.edit())
        self.stage("ENG-2", "grilled", *self.ANSWERS)
        self.assertIsNone(self.edit())
        self.stage("ENG-3", "intake", "--size", "Normal")
        self.stage("ENG-3", "grilled", *self.ANSWERS)
        self.stage("ENG-3", "challenged")
        self.assertIsNone(self.edit())
        self.stage("ENG-3", "intake", "--size", "Risky")  # The diff found a risk path.
        self.assertIn("has not recorded grilled and twinned and challenged", self.edit())
        self.stage("ENG-3", "grilled", *self.ANSWERS)
        self.stage("ENG-3", "challenged", "--no-twins", "x", ok=False)
        self.stage("ENG-3", "twinned", "--no-twins", "one good answer: a renamed column")
        self.assertIn("has not recorded challenged", self.edit())  # The twin waiver opens no build.
        self.stage("ENG-3", "challenged")
        self.assertIsNone(self.edit())
        self.stage("ENG-4", "intake", "--size", "Small")
        self.stage("ENG-4", "waived", "--by", "jorge", "--why", "go")
        self.stage("ENG-4", "intake", "--size", "Risky")
        self.assertIn("has not recorded grilled", self.edit())
        self.stage("ENG-4", "intake", ok=False)
        self.stage("ENG-9", "grilled", *self.ANSWERS, ok=False)

    def test_the_checkout_and_its_worktrees_share_the_run_and_the_main_policy(self):
        old = self.tmp / "project-old"  # Forked before the project opted in.
        git(self.project, "worktree", "add", "-q", "--detach", str(old), "HEAD~1")
        self.assertNotIn("Gate paths", (old / "ALEGRESTACK.md").read_text())
        self.assertIn("no ticket in progress", self.edit(root=old))
        self.stage("ENG-5", "intake", "--size", "Normal")
        self.stage("ENG-5", "grilled", *self.ANSWERS, cwd=old)
        self.stage("ENG-5", "challenged")
        worktree = self.tmp / "project-eng-5"
        git(self.project, "worktree", "add", "-q", str(worktree))
        self.assertIsNone(self.edit(root=worktree))
        self.assertIn("source edits are open", self.stage(cwd=worktree))
        git(self.project, "worktree", "remove", str(worktree))
        self.stage("ENG-5", "done")
        self.assertIn("no ticket in progress", self.edit())

    def test_each_lead_has_its_own_run(self):
        self.stage("ENG-6", "intake", "--size", "Tiny")
        self.assertIsNone(self.edit())
        self.assertIn("this session has no ticket in progress.", self.edit(session_id="other"))
        consult = {"command": "codex exec 'what does this module do' -s read-only < /dev/null"}
        self.assertIsNone(self.call("Bash", consult, session_id="other"))
        self.stage("ENG-7", "intake", "--size", "Small", session_id="other")
        self.assertIn("has not recorded grilled", self.edit(session_id="other"))
        self.assertIsNone(self.edit())

    def test_submodules_and_their_worktrees_use_the_parents_paths_and_run(self):
        (self.project / "ALEGRESTACK.md").write_text("**Gate paths:** `scripts` `backend/src` `ios/src`\n")
        child = self.repo("child")
        git(self.project, "submodule", "add", "-q", "--name", "server", str(child), "backend")
        git(self.project, "clone", "-q", str(child), "ios")
        checkouts = []
        for name in ("backend", "ios"):
            main, linked = self.project / name, self.tmp / f"worktrees/{name}"
            git(main, "worktree", "add", "-q", "--detach", str(linked))
            for checkout in (main, linked):
                checkouts.append(checkout)
                refusal = self.edit("src/app.py", root=checkout)
                self.assertIsNotNone(refusal, f"{checkout} let the source edit through before intake")
                self.assertIn(f"{name}/src/app.py is the project's source", refusal)
                self.assertIsNone(self.edit("examples/app.py", root=checkout))

        self.stage("ENG-18", "intake", "--size", "Tiny", cwd=checkouts[-1])
        self.assertIn("ENG-18 (Tiny)", self.stage())
        self.assertIsNone(self.edit("scripts/run.py"))
        for checkout in checkouts:
            self.assertIsNone(self.edit("src/app.py", root=checkout))
        self.stage("ENG-18", "done", cwd=checkouts[0])
        self.assertIn("no ticket in progress", self.edit("scripts/run.py"))

    def test_submodule_with_its_own_settings_has_its_own_gate_and_run(self):
        (self.project / "ALEGRESTACK.md").write_text("**Gate paths:** `scripts` `backend/other`\n")
        child = self.repo("child", enrolled=True)
        git(self.project, "submodule", "add", "-q", str(child), "backend")
        checkout = self.tmp / "worktrees/backend"
        git(self.project / "backend", "worktree", "add", "-q", "--detach", str(checkout))
        (self.project / "backend/ALEGRESTACK.md").write_text("**Gate paths:** `src`\n")
        self.stage("ENG-18", "intake", "--size", "Tiny")
        refusal = self.edit("src/app.py", root=checkout)
        self.assertIsNotNone(refusal, "The linked worktree let the source edit through before child intake")
        self.assertIn("src/app.py is the project's source", refusal)
        self.assertIsNone(self.edit("other/app.py", root=checkout))
        self.stage("ENG-19", "intake", "--size", "Tiny", cwd=checkout)
        self.assertIsNone(self.edit("src/app.py", root=self.project / "backend"))
        self.assertIn("ENG-18 (Tiny)", self.stage())

    def test_helpers_pass_and_only_an_opening_brief_makes_one(self):
        self.assertIsNone(self.edit(agent_id="agent-1"))
        self.assertIn("only the lead session records", self.stage("ENG-1", "intake", "--size", "Tiny",
                                                                 ok=False, agent_id="agent-1"))
        prompt = lambda session, text, cwd=self.project: self.run_hook("user-prompt", cwd, json.dumps(
            {"cwd": str(cwd), "session_id": session, "prompt": text}))
        brief = f"Read {ROOT}/worker.md before anything else. Build it."
        prompt("child", brief)
        self.assertIsNone(self.edit(session_id="child"))
        prompt("lead", "fix the footer")
        prompt("lead", brief)
        self.assertIsNotNone(self.edit(session_id="lead"))
        elsewhere = self.repo("plain")
        self.assertEqual(prompt("roamer", "what is this?", elsewhere), "")
        self.assertIn("AlegreStack intake", prompt("roamer", "now fix the footer"))

    def test_docs_tests_shell_writes_and_other_projects_pass(self):
        for path in ("docs/plan.md", "plans/pages/x.html", "ALEGRESTACK.md", "ts/src/app.test.tsx",
                     "ts/src/tests/helper.ts", "ts/src/README.md", "scriptsx/run.sh", "../elsewhere/ts/src/a.ts"):
            with self.subTest(path=path):
                self.assertIsNone(self.edit(path))
        self.assertIsNone(self.call("Bash", {"command": "echo x > ts/src/a.ts"}))  # Not a sandbox.
        self.assertIn("ts/src/a.ts", self.call("apply_patch", {
            "command": "*** Begin Patch\n*** Update File: ts/src/a.ts\n@@\n-a\n+b\n*** End Patch\n"}))
        (self.project / "ALEGRESTACK.md").write_text("Tracker: none\n")
        git(self.project, "commit", "-qam", "Ungate")
        self.assertIsNone(self.edit())

    def test_waiver_needs_who_and_why_and_then_allows(self):
        self.stage("ENG-8", "intake", "--size", "Risky")
        self.assertIn("--by <name> --why", self.stage("ENG-8", "waived", "--by", "jorge", ok=False))
        self.stage("ENG-8", "waived", "--by", "jorge", "--why", "just build it")
        self.assertIsNone(self.edit())
        record = json.loads((self.project / ".git/alegrestack/runs/lead.json").read_text())
        self.assertEqual(record["stages"]["waived"]["why"], "just build it")

    def test_an_unreadable_record_refuses_with_its_diagnosis(self):
        self.stage("ENG-10", "intake", "--size", "Tiny")
        record = self.project / ".git/alegrestack/runs/lead.json"
        for broken in ("{not json", '{"ticket": "ENG-10", "size": "Huge", "stages": {}}', "[]"):
            with self.subTest(broken=broken):
                record.write_text(broken)
                self.assertIn("the stage record cannot be used", self.edit())
                self.assertIn("the stage record cannot be used", self.call("Bash", {"command": "codex exec x"}))
                self.assertIn(str(record), self.stage(ok=False))
                self.stage("ENG-10", "grilled", *self.ANSWERS, ok=False)
        self.assertIn("An unreadable record was in progress", self.stage("ENG-10", "intake", "--size", "Tiny"))
        self.assertIsNone(self.edit())

    def test_other_vendor_launch_waits_for_the_grilling(self):
        launches = [("Bash", {"command": "scripts/agents/codex.sh approach /tmp/o.md --ticket ENG-12"}),
                    ("Bash", {"command": "CODEX_REVIEW_REPO=. bash -x scripts/agents/codex.sh spec /tmp/o.md"}),
                    ("Bash", {"command": "bash -o pipefail --rcfile /dev/null scripts/agents/codex.sh spec o.md"}),
                    ("Bash", {"command": "codex -m gpt-6 -c x=1 exec 'review the plan' < /dev/null"}),
                    ("mcp__t3-code__delegate_task", {"task": "twin design", "target": {"driverKind": "codex", "model": "gpt-6.2-sol"}})]
        for tool, tool_input in launches:  # A consult outside next has no ticket.
            self.assertIsNone(self.call(tool, tool_input))
        self.stage("ENG-12", "intake", "--size", "Risky")
        for tool, tool_input in launches:
            with self.subTest(tool=tool, tool_input=tool_input):
                reason = self.call(tool, tool_input)
                self.assertIn("starts the other vendor", reason)
                self.assertIn("has not recorded grilled at that size", reason)
        same = [("mcp__t3-code__delegate_task", {"task": "x", "target": {"model": "claude-opus-5-5"}}),
                ("mcp__t3-code__delegate_task", {"task": "x", "target": {"driverKind": "claudeAgent", "model": "claude-opus-5-5"}}),
                ("Bash", {"command": "codex --version"}), ("Bash", {"command": "claude -p 'x'"})]
        for tool, tool_input in same:
            self.assertIsNone(self.call(tool, tool_input))
        codex_lead = {"turn_id": "t1"}  # A Codex lead: Claude is the other vendor.
        self.assertIn("starts the other vendor", self.call("Bash", {"command": "claude -p 'twin' < /dev/null"}, **codex_lead))
        self.assertIsNone(self.call("Bash", {"command": "scripts/agents/codex.sh approach /tmp/o.md"}, **codex_lead))
        self.stage("ENG-12", "grilled", *self.ANSWERS)
        for tool, tool_input in launches:
            self.assertIsNone(self.call(tool, tool_input))

    def test_an_isolated_t3_reader_waits_for_grilling_and_can_prepare_a_twin(self):
        tool = "mcp__t3-code__delegate_task"
        reader = {"task": "Read the design", "isolation": "worktree",
                  "target": {"driverKind": "codex", "model": "gpt-6.2-sol"}}
        self.stage("ENG-20", "intake", "--size", "Risky")
        for role in ("research", "review"):
            self.assertIn("has not recorded grilled at that size", self.call(tool, {**reader, "role": role}))
        self.stage("ENG-20", "grilled", *self.ANSWERS)
        for role in ("research", "review"):
            self.assertIsNone(self.call(tool, {**reader, "role": role}))
        self.assertIn("has not recorded twinned at that size", self.call(tool, {**reader, "role": "implementation"}))

    def test_a_helper_that_builds_waits_like_an_edit(self):
        builders = [("Agent", {"prompt": "x", "subagent_type": "alegre-worker"}), ("Agent", {"prompt": "x"}),
                    ("Task", {"prompt": "x", "subagent_type": "general-purpose"}),
                    ("spawn_agent", {"message": "x", "model": "gpt-6.2-sol", "agent_type": "worker"}), ("spawn_agent", {"message": "x", "model": "gpt-6.2-sol"}),
                    ("mcp__t3-code__delegate_task", {"task": "x", "target": {"model": "claude-opus-5-5"}, "role": "implementation"})]
        readers = [("Agent", {"prompt": "x", "subagent_type": kind})
                   for kind in ("alegre-scout", "alegre-reviewer", "alegre-verifier")]
        readers.append(("spawn_agent", {"message": "x", "model": "gpt-6.2-sol", "agent_type": "explorer"}))
        self.stage("ENG-13", "intake", "--size", "Normal")
        self.stage("ENG-13", "grilled", *self.ANSWERS)
        for tool, tool_input in builders:
            with self.subTest(tool=tool, tool_input=tool_input):
                self.assertIn("has not recorded challenged", self.call(tool, tool_input))
        for tool, tool_input in readers:
            self.assertIsNone(self.call(tool, tool_input))
        self.stage("ENG-13", "challenged")
        for tool, tool_input in builders:
            self.assertIsNone(self.call(tool, tool_input))

    def test_the_challenge_s_helpers_start_in_their_own_worktree(self):
        probes = [("Agent", {"prompt": "x", "subagent_type": "alegre-worker", "isolation": "worktree"}),
                  ("mcp__t3-code__delegate_task", {"task": "x", "target": {"model": "claude-opus-5-5"}, "isolation": "worktree"})]
        shared = [("Agent", {"prompt": "x", "subagent_type": "alegre-worker"}),
                  ("mcp__t3-code__delegate_task", {"task": "x", "target": {"model": "claude-opus-5-5"}, "role": "implementation"})]
        self.stage("ENG-16", "intake", "--size", "Risky")
        self.stage("ENG-16", "grilled", *self.ANSWERS)
        for tool, tool_input in probes:
            self.assertIn("has not recorded twinned at that size", self.call(tool, tool_input))
        self.stage("ENG-16", "twinned", *self.TWIN_REFS)
        for tool, tool_input in probes:
            self.assertIsNone(self.call(tool, tool_input))
        for tool, tool_input in shared:
            self.assertIn("has not recorded challenged", self.call(tool, tool_input))

    def test_a_status_read_never_waits_and_a_write_gives_up_on_a_held_lock(self):
        import fcntl
        self.stage("ENG-14", "intake", "--size", "Risky")
        with open(self.project / ".git/alegrestack/lock", "a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            started = time.monotonic()
            self.assertIn("intake recorded", self.stage())
            self.assertLess(time.monotonic() - started, 1.5)
            event = json.dumps({"cwd": str(self.project), "tool_name": "Bash", "session_id": "lead",
                                "tool_input": {"command": "alegrestack stage ENG-14 grilled"}})
            writer = subprocess.run([str(HOOK), "pre-guard"], cwd=self.project, env=self.env, input=event,
                                    capture_output=True, text=True, timeout=10)
            self.assertIn("another session is recording a stage here", writer.stdout)
        self.stage("ENG-14", "grilled", *self.ANSWERS)

    def test_an_allowed_patch_of_twenty_files_reads_git_once(self):
        self.stage("ENG-15", "intake", "--size", "Tiny")
        stub, log = self.tmp / "gitstub", self.tmp / "git.log"
        stub.mkdir()
        (stub / "git").write_text(f'#!/bin/sh\necho "$*" >> "{log}"\nexec {shutil.which("git")} "$@"\n')
        (stub / "git").chmod(0o755)
        patch = "*** Begin Patch\n" + "".join(f"*** Update File: ts/src/m{n}/f{n}.ts\n@@\n-a\n+b\n" for n in range(20))
        env = {**self.env, "PATH": f"{stub}:{self.env['PATH']}"}
        started = time.monotonic()
        self.assertIsNone(self.call("apply_patch", {"command": patch + "*** End Patch\n"}, env=env))
        elapsed = time.monotonic() - started
        self.assertEqual(len(log.read_text().splitlines()), 1)
        self.assertLess(elapsed, 2)


class Installer(Folder):
    def cli(self, *args):
        return subprocess.run([str(CLI), *args], capture_output=True, text=True,
                              env={**self.env, "HOME": str(self.tmp)}, timeout=60)

    def test_install_is_idempotent_and_keeps_other_settings(self):
        settings = self.tmp / ".claude/settings.json"
        settings.parent.mkdir()
        original = {"model": "x", "env": {"A": "1"}, "hooks": {
            "PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "rtk hook"}]}],
            "SessionStart": [{"hooks": [{"type": "command",
                                         "command": "/old/clone/hooks/alegrestack-hook session-start"}]}]}}
        settings.write_text(json.dumps(original))
        status = self.cli("hooks", "status")
        self.assertEqual(status.returncode, 1)
        self.assertIn("SessionStart session-start: installed with another command", status.stdout)
        self.assertIn("PreToolUse pre-merge: not installed", status.stdout)
        self.assertIn("PreToolUse pre-guard: not installed", status.stdout)

        result = self.cli("hooks", "install")
        self.assertEqual(result.returncode, 0, result.stderr)
        backups = list(settings.parent.glob("settings.json.alegrestack-backup-*"))
        self.assertEqual([json.loads(b.read_text()) for b in backups], [original])
        written = json.loads(settings.read_text())
        self.assertEqual((written["model"], written["env"]), ("x", {"A": "1"}))
        hooks = written["hooks"]
        self.assertEqual(hooks["PreToolUse"][0]["hooks"][0]["command"], "rtk hook")
        self.assertEqual(hooks["PreToolUse"][1], {"matcher": "Bash|.*[Mm]erge.*", "hooks": [
            {"type": "command", "command": f"{HOOK} pre-merge"}]})
        self.assertEqual(hooks["PreToolUse"][2], {"matcher": "Agent|Task|Bash|Edit|Write|MultiEdit|NotebookEdit|apply_patch|.*spawn_agent|.*delegate_task", "hooks": [
            {"type": "command", "command": f"{HOOK} pre-guard"}]})
        self.assertEqual(hooks["SessionStart"], [{"matcher": "startup|clear|compact", "hooks": [
            {"type": "command", "command": f"{HOOK} session-start"}]}])
        self.assertEqual(hooks["SubagentStart"], [{"hooks": [
            {"type": "command", "command": f"{HOOK} subagent-start"}]}])

        before = settings.read_text()
        again = self.cli("hooks", "install")
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertEqual(settings.read_text(), before)
        self.assertEqual(len(list(settings.parent.glob("settings.json.alegrestack-backup-*"))), 1)
        status = self.cli("hooks", "status")
        self.assertEqual(status.returncode, 0, status.stdout)
        self.assertEqual(status.stdout.count(": installed\n"), 10)

    def test_codex_gets_the_same_hooks_and_trusts_only_them(self):
        codex = self.tmp / ".codex"
        codex.mkdir()
        other = {"type": "command", "command": "keepresso codex-hook PreToolUse"}
        stop = {"type": "command", "command": f"{HOOK} pre-merge"}
        (codex / "hooks.json").write_text(json.dumps({"hooks": {"PreToolUse": [{"hooks": [other]}],
                                                                "Stop": [{"hooks": [stop]}]}}))
        result = self.cli("hooks", "install")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Trusted 5 AlegreStack hook(s) in Codex", result.stdout)
        claude = json.loads((self.tmp / ".claude/settings.json").read_text())["hooks"]
        written = json.loads((codex / "hooks.json").read_text())["hooks"]
        self.assertEqual(written["PreToolUse"][0], {"hooks": [other]})
        self.assertEqual(written["PreToolUse"][1:], claude["PreToolUse"])
        for event in ("SessionStart", "SubagentStart", "UserPromptSubmit"):
            self.assertEqual(written[event], claude[event])
        trusted = json.loads((codex / "trust.json").read_text())
        self.assertEqual(len(trusted), 5)
        self.assertFalse(any(key.endswith(("PreToolUse:0:0", "Stop:0:0", ":first")) for key in trusted))
        status = self.cli("hooks", "status")
        self.assertEqual(status.returncode, 0, status.stdout)
        self.assertEqual(status.stdout.count("Codex trust trusted"), 5)
        self.assertEqual(self.cli("hooks", "install").returncode, 0)
        self.assertEqual(len((codex / "writes.log").read_text().splitlines()), 1)

    def test_codex_not_installed_says_how_to_finish(self):
        self.env["ALEGRESTACK_CODEX"] = str(self.tmp / "missing-codex")
        result = self.cli("hooks", "install")
        self.assertEqual(result.returncode, 0)
        self.assertIn("/hooks", result.stderr)
        self.assertTrue((self.tmp / ".codex/hooks.json").exists())
        self.assertEqual(self.cli("hooks", "status").returncode, 1)

    def test_codex_trust_failure_fails_install(self):
        broken = self.tmp / "stub/broken-codex"
        broken.write_text("#!/bin/sh\nexit 3\n")
        broken.chmod(0o755)
        for env in ({"ALEGRESTACK_CODEX": str(broken)}, {"STUB_CODEX_EMPTY": "1"}):
            with self.subTest(env=env):
                result = subprocess.run([str(CLI), "hooks", "install"], capture_output=True, text=True,
                                        env={**self.env, "HOME": str(self.tmp), **env}, timeout=60)
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn("/hooks", result.stderr)
                self.assertFalse((self.tmp / ".codex/trust.json").exists())

    def test_install_fails_unless_all_four_entries_are_trusted_after_the_write(self):
        for env in ({"STUB_CODEX_DROP": "1"}, {"STUB_CODEX_FORGET": "1"}):
            with self.subTest(env=env):
                result = subprocess.run([str(CLI), "hooks", "install"], capture_output=True, text=True,
                                        env={**self.env, "HOME": str(self.tmp), **env}, timeout=60)
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn("/hooks", result.stderr)

    def test_codex_trust_goes_to_the_codex_home_not_the_linked_file(self):
        dotfiles = self.tmp / "dotfiles"
        dotfiles.mkdir()
        (dotfiles / "hooks.json").write_text("{}")
        (self.tmp / ".codex").mkdir()
        (self.tmp / ".codex/hooks.json").symlink_to(dotfiles / "hooks.json")
        result = self.cli("hooks", "install")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("SubagentStart", (dotfiles / "hooks.json").read_text())
        self.assertEqual(len(json.loads((self.tmp / ".codex/trust.json").read_text())), 5)
        self.assertFalse((dotfiles / "trust.json").exists())

    def test_status_reports_an_old_matcher(self):
        self.assertEqual(self.cli("hooks", "install").returncode, 0)
        settings = self.tmp / ".claude/settings.json"
        written = json.loads(settings.read_text())
        written["hooks"]["PreToolUse"][0]["matcher"] = "Bash"
        settings.write_text(json.dumps(written))
        status = self.cli("hooks", "status")
        self.assertEqual(status.returncode, 1)
        self.assertIn("PreToolUse pre-merge: installed with another matcher: Bash", status.stdout)
        self.assertEqual(self.cli("hooks", "install").returncode, 0)
        self.assertEqual(self.cli("hooks", "status").returncode, 0)

    def test_any_local_skill_with_a_shared_name_stops_install(self):
        project = self.repo("project")
        local = project / ".agents/skills/alegre-review"
        local.mkdir(parents=True)
        (local / "SKILL.md").write_text("Local review\n")
        result = self.cli("install", str(project), "--url", str(ROOT))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("local alegre-review skill", result.stderr)
        self.assertIn("Migrate existing skills", result.stderr)
        self.assertFalse((project / ".alegrestack").exists())
        self.assertEqual((local / "SKILL.md").read_text(), "Local review\n")

    def test_install_creates_settings_and_refuses_broken_json(self):
        self.assertEqual(self.cli("hooks", "install").returncode, 0)
        self.assertIn("SubagentStart", json.loads((self.tmp / ".claude/settings.json").read_text())["hooks"])
        (self.tmp / ".claude/settings.json").write_text("{broken")
        result = self.cli("hooks", "install")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual((self.tmp / ".claude/settings.json").read_text(), "{broken")

    def test_wrong_arguments(self):
        self.assertEqual(self.cli("hooks").returncode, 2)
        self.assertEqual(self.cli("hooks", "remove").returncode, 2)
        self.assertEqual(self.cli("agents").returncode, 2)
        self.assertEqual(self.cli("agents", "uninstall").returncode, 2)

    def agent_folders(self):
        return {"claude": (self.tmp / ".claude/agents", ".md"), "codex": (self.tmp / ".codex/agents", ".toml")}

    def test_agents_link_idempotently_and_never_replace_a_foreign_file(self):
        claude = self.tmp / ".claude/agents"
        claude.mkdir(parents=True)
        (claude / "alegre-scout.md").write_text("Jorge's own scout\n")
        (claude / "mine.md").write_text("Another agent\n")
        (claude / "alegre-old.md").symlink_to("/gone/clone/agents/claude/alegre-old.md")
        result = self.cli("agents", "install")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.count("is not on your PATH"), 1)
        self.env["PATH"] = f"{self.tmp / '.local/bin'}{os.pathsep}{self.env['PATH']}"
        self.assertIn("alegre-scout.md is not AlegreStack's link", result.stderr)
        self.assertIn("removed alegre-old.md", result.stdout)
        self.assertEqual((claude / "alegre-scout.md").read_text(), "Jorge's own scout\n")
        self.assertEqual((claude / "mine.md").read_text(), "Another agent\n")
        for host, (folder, suffix) in self.agent_folders().items():
            for source in (ROOT / "agents" / host).glob(f"*{suffix}"):
                if source.name == "alegre-scout.md":
                    continue
                with self.subTest(source=source):
                    self.assertEqual(os.readlink(folder / source.name), str(source))
        self.assertEqual(len(list((self.tmp / ".codex/agents").iterdir())), 4)
        status = self.cli("agents", "status")
        self.assertEqual(status.returncode, 1)
        self.assertIn("alegre-scout.md: a file AlegreStack did not link", status.stdout)

        (claude / "alegre-scout.md").unlink()
        (claude / "alegre-worker.md").unlink()
        (claude / "alegre-worker.md").symlink_to("/old/clone/agents/claude/alegre-worker.md")
        self.assertIn("linked to another clone", self.cli("agents", "status").stdout)
        self.assertEqual(self.cli("agents", "install").returncode, 0)
        before = sorted((p.name, os.readlink(p)) for p in claude.iterdir() if p.is_symlink())
        again = self.cli("agents", "install")
        self.assertEqual((again.returncode, again.stdout, again.stderr), (0, "", ""))
        self.assertEqual(sorted((p.name, os.readlink(p)) for p in claude.iterdir() if p.is_symlink()), before)
        status = self.cli("agents", "status")
        self.assertEqual(status.returncode, 0, status.stdout)
        self.assertEqual(status.stdout.count(": linked\n"), 9)

    def test_the_command_runs_through_its_link(self):
        self.assertEqual(self.cli("agents", "install").returncode, 0)
        link = self.tmp / ".local/bin/alegrestack"
        self.assertEqual(os.readlink(link), str(CLI))
        result = subprocess.run([str(link), "hooks", "install"], capture_output=True, text=True,
                                env={**self.env, "HOME": str(self.tmp)}, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f"{HOOK} pre-merge", (self.tmp / ".claude/settings.json").read_text())

    def test_other_commands_in_the_bin_folder_are_never_ours(self):
        commands = self.tmp / ".local/bin"
        commands.mkdir(parents=True)
        (commands / "ruff").symlink_to("/opt/homebrew/bin/ruff")
        (commands / "tool").symlink_to("/old/clone/bin/tool")
        self.assertEqual(self.cli("agents", "install").returncode, 0)
        self.assertNotIn("ruff", self.cli("agents", "status").stdout)
        self.assertEqual(self.cli("agents", "remove").returncode, 0)
        self.assertEqual(sorted((p.name, os.readlink(p)) for p in commands.iterdir()),
                         [("ruff", "/opt/homebrew/bin/ruff"), ("tool", "/old/clone/bin/tool")])

    def test_agents_remove_deletes_only_its_links(self):
        self.assertEqual(self.cli("agents", "install").returncode, 0)
        (self.tmp / ".claude/agents/mine.md").write_text("Another agent\n")
        result = self.cli("agents", "remove")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([p.name for p in (self.tmp / ".claude/agents").iterdir()], ["mine.md"])
        self.assertEqual(list((self.tmp / ".codex/agents").iterdir()), [])
        self.assertEqual(self.cli("agents", "status").returncode, 1)

    def test_codex_home_moves_the_codex_folder(self):
        self.env["CODEX_HOME"] = str(self.tmp / "codex-home")
        self.assertEqual(self.cli("agents", "install").returncode, 0)
        self.assertEqual(len(list((self.tmp / "codex-home/agents").glob("*.toml"))), 4)
        self.assertFalse((self.tmp / ".codex").exists())

    def test_definitions_pin_their_model_and_never_spawn(self):
        expected = {"alegre-worker": ("opus", "high"), "alegre-reviewer": ("opus", "high"),
                    "alegre-scout": ("sonnet", "medium"), "alegre-verifier": ("sonnet", "medium")}
        for name, (model, effort) in expected.items():
            with self.subTest(name=name):
                front = (ROOT / f"agents/claude/{name}.md").read_text().split("---\n")[1]
                fields = dict(line.split(": ", 1) for line in front.strip().splitlines())
                self.assertEqual((fields["name"], fields["model"], fields["effort"]), (name, model, effort))
                self.assertIn("Agent", [t.strip() for t in fields["disallowedTools"].split(",")])
                codex = (ROOT / f"agents/codex/{name}.toml").read_text()
                self.assertIn(f'name = "{name}"', codex)
                # Only the keys Codex documents for an agent file; it has none that stops a helper spawning.
                keys = set(re.findall(r"^(\w+) =", codex, re.M))
                self.assertEqual(keys, {"name", "description", "model", "model_reasoning_effort",
                                        "developer_instructions"})
                # Jorge, 2026-12-05: Codex helpers run Sol, never the lead's model by default.
                self.assertIn('model = "gpt-6.2-sol"', codex)
                self.assertIn(f'model_reasoning_effort = "{effort}"', codex)
                self.assertNotRegex(codex, r"(?m)^\[")
