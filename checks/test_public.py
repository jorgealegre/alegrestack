"""Executable checks for the public check: planted leaks fail it, and this repository passes it."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CHECK = ROOT / "checks/public.py"
# Planted leaks are assembled at run time, so this file passes the check it tests.
MAIL = "owner" + "@private-mail.test"
GIT = ["git", "-c", "user.name=Check", "-c", "user.email=check@localhost", "-c", "init.defaultBranch=main",
       "-c", "core.hooksPath=/dev/null"]


class PublicCheck(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(subprocess.run, ["rm", "-rf", str(self.tmp)])
        self.home = self.tmp / "home/owner"
        config = self.tmp / "config/alegrestack"
        config.mkdir(parents=True)
        self.home.mkdir(parents=True)
        project = self.tmp / "work/acme-widgets"
        project.mkdir(parents=True)
        subprocess.run([*GIT, "init", "-q", project], check=True)
        subprocess.run([*GIT, "-C", project, "remote", "add", "origin", "git@github.com:owner/widget-cloud.git"],
                       check=True)
        self.repo = self.tmp / "work/stack"
        subprocess.run([*GIT, "init", "-q", self.repo], check=True)
        subprocess.run([*GIT, "-C", self.repo, "remote", "add", "origin", "git@github.com:owner/stack.git"],
                       check=True)
        subprocess.run([*GIT, "-C", self.repo, "config", "user.email", MAIL], check=True)
        (config / "projects").write_text(f"{project}\n{self.repo}\n")
        (config / "private-terms").write_text("# people and products\nMarta Quiroga\nGizmo Pro\nACM-\n")
        self.env = {**os.environ, "XDG_CONFIG_HOME": str(self.tmp / "config"), "HOME": str(self.home)}

    def commit(self, name, text):
        path = self.repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        subprocess.run([*GIT, "-C", self.repo, "add", name], check=True)

    def run_check(self, *args):
        return subprocess.run([sys.executable, CHECK, self.repo, *args], env=self.env, capture_output=True, text=True)

    def test_clean_text_passes(self):
        self.commit("README.md", "The stack. Ask Jorge. See /Users/you/proj and noreply@anthropic.com.\n"
                                 "Clone git@github.com:owner/stack.git; pin pele@1.9.0; a widget in the cloud.\n"
                                 "Paths like /home/profile, /home/user and /Users/name/proj are placeholders.\n")
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_each_planted_leak_fails(self):
        leaks = {"project folder": "Ported from acme-widgets.",
                 "spelled apart": "Ported from the Acme Widgets app.",
                 "origin repository": "See github.com/owner/widget-cloud/tree/main.",
                 "private person": "Marta quiroga asked for it.",
                 "private product": "The gizmo-pro screen.",
                 "ticket id": "Fixed in ACM-427.",
                 "lowercase ticket in a branch name": "git worktree add -b acm-427 ../ios-acm-427",
                 "home path": f"Work in {self.home}/Developer/stack.",
                 "other user path": "Open /Users" + "/someoneelse/notes.",
                 "git email": f"Write to {MAIL}.",
                 "any email": "Or to friend" + "@mail.example-co.com."}
        for label, text in leaks.items():
            with self.subTest(label):
                self.commit("leak.md", f"Fine line.\n{text}\n")
                result = self.run_check()
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn("leak.md:2:", result.stdout)

    def test_untracked_files_and_own_name_are_ignored(self):
        self.commit("README.md", "The stack repository is called stack.\n")
        (self.repo / "notes.md").write_text("acme-widgets\n")
        self.assertEqual(self.run_check().returncode, 0)

    def test_commit_message(self):
        self.commit("README.md", "Clean.\n")
        self.assertEqual(self.run_check("--message", "Add a check").returncode, 0)
        result = self.run_check("--message", "Port the ACM-12 fix from acme-widgets")
        self.assertEqual(result.returncode, 1)
        self.assertIn("message:1: ticket id: ACM-12", result.stdout)
        subprocess.run([*GIT, "-C", self.repo, "commit", "-q", "-m", "Mention Gizmo Pro"], check=True)
        self.assertEqual(self.run_check("--commits", "HEAD").returncode, 1)
        self.assertEqual(self.run_check("--commits", "nothing..HEAD").returncode, 2)

    def git_commit(self, message, email="check@localhost"):
        subprocess.run([*GIT, "-C", self.repo, "-c", f"user.email={email}", "commit", "-q", "--allow-empty",
                        "-m", message], check=True)

    def test_commit_author_and_committer_emails(self):
        self.commit("README.md", "Clean.\n")
        self.git_commit("Start", email="12345+owner@users.noreply.github.com")
        self.assertEqual(self.run_check("--commits", "HEAD").returncode, 0)
        self.git_commit("Plain message")
        self.assertEqual(self.run_check("--commits", "HEAD").returncode, 0)
        self.git_commit("Plain message", email=MAIL)
        result = self.run_check("--commits", "HEAD~1..HEAD")
        self.assertEqual(result.returncode, 1)
        self.assertIn("author email", result.stdout)
        self.assertIn("committer email", result.stdout)
        self.git_commit("Ssh-shaped address", email="git" + "@corporate.test")
        result = self.run_check("--commits", "HEAD~1..HEAD")
        self.assertEqual(result.returncode, 1)
        self.assertIn("author email: git@corporate.test", result.stdout)

    def test_outgoing_commits_are_scanned_for_added_lines_and_paths(self):
        self.commit("README.md", "Clean.\n")
        self.git_commit("Start")
        self.commit("notes.md", "Fine.\nPorted from acme-widgets.\n")
        self.git_commit("Add notes")
        (self.repo / "notes.md").write_text("Fine.\n")
        self.commit("docs/gizmo-pro.md", "Fine.\n")
        self.git_commit("Clean notes, add a page")
        subprocess.run([*GIT, "-C", self.repo, "mv", "docs/gizmo-pro.md", "docs/page.md"], check=True)
        self.git_commit("Rename the page")
        self.assertEqual(self.run_check().returncode, 0)  # The tree is clean now.
        self.assertEqual(self.run_check("--commits", "HEAD~1..HEAD").returncode, 0)  # A rename to a clean name.
        result = self.run_check("--commits", "HEAD~3..HEAD~2")
        self.assertEqual(result.returncode, 1)
        self.assertIn("notes.md:+2: private term: acme-widgets", result.stdout)
        result = self.run_check("--commits", "HEAD~2..HEAD~1")
        self.assertIn("docs/gizmo-pro.md: private term", result.stdout)

    def test_an_added_line_that_looks_like_a_patch_header_is_scanned(self):
        self.commit("README.md", "Clean.\n")
        self.git_commit("Start")
        self.commit("notes.md", "Fine.\n++ acme-widgets\n+++ gizmo pro\n--- fine\n")
        self.git_commit("Add notes")
        (self.repo / "notes.md").write_text("Fine.\n")
        self.commit("notes.md", "Fine.\n")
        self.git_commit("Clean notes")
        result = self.run_check("--commits", "HEAD~2..HEAD~1")
        self.assertEqual(result.returncode, 1)
        self.assertIn("notes.md:+2: private term: acme-widgets", result.stdout)
        self.assertIn("notes.md:+3: private term: gizmo pro", result.stdout)
        self.assertEqual(self.run_check("--commits", "HEAD~1..HEAD").returncode, 0)  # Removed lines are fine.

    def test_this_repository_is_public(self):
        result = subprocess.run([sys.executable, CHECK, ROOT], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
