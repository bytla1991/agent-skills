"""Tests for the safety rules in workspace_tools (no Azure or Agent Framework needed)."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from workspace_tools import ToolError, make_tools  # noqa: E402


def tools(ws, mode):
    return {f.__name__: f for f in make_tools(ws, mode)}


def git(ws, *args):
    subprocess.run(["git", *args], cwd=ws, check=True, capture_output=True)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ws = Path(self.tmp.name)
        (self.ws / "app.py").write_text("print('hi')\n")
        (self.ws / ".env").write_text("SECRET=1\n")
        (self.ws / "tests").mkdir()
        (self.ws / "tests" / "test_ok.py").write_text(
            "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self):\n        self.assertTrue(True)\n")
        git(self.ws, "init", "-q", "-b", "main")
        git(self.ws, "config", "user.email", "t@example.com")
        git(self.ws, "config", "user.name", "Test")
        git(self.ws, "add", "-A")
        git(self.ws, "commit", "-q", "-m", "init")

    def tearDown(self):
        self.tmp.cleanup()


class ModeToolSets(Base):
    def test_each_mode_gets_only_its_tools(self):
        read = {"list_files", "read_file", "git_log", "write_file"}
        build = read | {"git_diff", "git_create_branch", "git_commit", "git_restore", "run_tests"}
        self.assertEqual(set(tools(self.ws, "plan")), read)
        self.assertEqual(set(tools(self.ws, "review")), read | {"git_diff", "pr_diff"})
        self.assertEqual(set(tools(self.ws, "implement")), build)
        self.assertEqual(set(tools(self.ws, "autobuild")), build)

    def test_unknown_mode_rejected(self):
        with self.assertRaises(ValueError):
            make_tools(self.ws, "deploy")


class FileSafety(Base):
    def test_cannot_escape_workspace(self):
        with self.assertRaises(ToolError):
            tools(self.ws, "plan")["read_file"]("../outside.txt")

    def test_secrets_are_hidden_and_blocked(self):
        t = tools(self.ws, "review")
        self.assertNotIn(".env", t["list_files"]("."))
        for path in (".env", ".git/config"):
            with self.assertRaises(ToolError):
                t["read_file"](path)

    def test_plan_and_review_write_only_to_their_folder(self):
        for mode, folder in (("plan", "plans"), ("review", "reviews")):
            t = tools(self.ws, mode)
            with self.assertRaises(ToolError):
                t["write_file"]("app.py", "x")
            self.assertIn(f"{folder}/x.md", t["write_file"](f"{folder}/x.md", "# ok"))


class BranchSafety(Base):
    def test_autobuild_only_on_autobuild_branches(self):
        t = tools(self.ws, "autobuild")
        with self.assertRaises(ToolError):
            t["write_file"]("app.py", "x")           # still on main
        with self.assertRaises(ToolError):
            t["git_commit"]("sneaky")                 # still on main
        with self.assertRaises(ToolError):
            t["git_create_branch"]("feature/x")       # wrong prefix for autobuild
        t["git_create_branch"]("autobuild/demo-20261203")
        t["write_file"]("app.py", "print('changed')\n")
        self.assertIn("T1", t["git_commit"]("T1 change greeting"))

    def test_implement_only_on_feature_branches(self):
        t = tools(self.ws, "implement")
        with self.assertRaises(ToolError):
            t["git_create_branch"]("autobuild/x")
        t["git_create_branch"]("feature/greeting")
        t["write_file"]("app.py", "print('hello')\n")
        self.assertIn("print('hello')", t["git_diff"]())
        self.assertIn("T2", t["git_commit"]("T2 new greeting"))

    def test_branch_names_cannot_inject_options(self):
        t = tools(self.ws, "implement")
        for bad in ("feature/x y", "--force", "feature/../../main", "feature/$(rm)"):
            with self.assertRaises(ToolError):
                t["git_create_branch"](bad)

    def test_restore_discards_uncommitted_work(self):
        t = tools(self.ws, "autobuild")
        t["git_create_branch"]("autobuild/demo-20261203")
        t["write_file"]("app.py", "broken(\n")
        t["write_file"]("new.py", "x = 1\n")
        t["git_restore"]()
        self.assertEqual((self.ws / "app.py").read_text(), "print('hi')\n")
        self.assertFalse((self.ws / "new.py").exists())

    def test_run_tests_reports_result(self):
        with mock.patch.dict(os.environ, {"TEST_COMMAND": f"{sys.executable} -m unittest discover -s tests"}):
            self.assertTrue(tools(self.ws, "autobuild")["run_tests"]().startswith("PASSED"))


class ReviewTools(Base):
    def test_git_diff_between_branches(self):
        impl = tools(self.ws, "implement")
        impl["git_create_branch"]("feature/greeting")
        impl["write_file"]("app.py", "print('hello')\n")
        impl["git_commit"]("change greeting")
        diff = tools(self.ws, "review")["git_diff"]("main", "feature/greeting")
        self.assertIn("-print('hi')", diff)
        self.assertIn("+print('hello')", diff)

    def test_git_diff_rejects_option_injection(self):
        t = tools(self.ws, "review")
        for bad in ("--output=/tmp/x", "main;rm", "a..b"):
            with self.assertRaises(ToolError):
                t["git_diff"](bad)

    def test_pr_diff_without_gh_explains(self):
        with mock.patch("workspace_tools.shutil.which", return_value=None):
            with self.assertRaises(ToolError) as ctx:
                tools(self.ws, "review")["pr_diff"](42)
        self.assertIn("gh", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
