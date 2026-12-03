"""Workspace tools for the plan, implement, autobuild and code-review agents.

Plain Python functions with type annotations and docstrings: Agent Framework turns
them into function tools. The safety rules live here in code, not only in the
skills' instructions, so a confused or manipulated model still cannot:

* read or write outside the workspace folder,
* touch secrets (.env, keys, certificates) or the .git folder,
* commit anywhere except its own branch type (feature/* for implement, autobuild/* for autobuild),
* push, merge, approve or deploy (no such tools exist).

Tools per mode:

    plan       list_files, read_file, git_log, write_file (plans/ only)
    implement  + git_diff, git_create_branch (feature/*), git_commit, git_restore, run_tests
    autobuild  same as implement, on autobuild/* branches
    review     list_files, read_file, git_log, git_diff, pr_diff, write_file (reviews/ only)
"""

from __future__ import annotations

import os
import re
import shlex
import shutil
import subprocess
from pathlib import Path
from typing import Annotated, Callable

from pydantic import Field

MODES = {"plan", "implement", "autobuild", "review"}
BRANCH_PREFIX = {"implement": "feature/", "autobuild": "autobuild/"}
WRITE_ONLY_UNDER = {"plan": "plans", "review": "reviews"}

PROTECTED_DIRS = {".git", "secrets", "infra", ".venv", "node_modules"}
PROTECTED_SUFFIXES = {".pem", ".key", ".pfx", ".p12", ".crt"}
SKIP_IN_LISTING = {".git", "__pycache__", ".venv", "node_modules"}
MAX_READ_BYTES = 100_000
MAX_DIFF_CHARS = 60_000
MAX_LIST_ENTRIES = 300
SAFE_REF = re.compile(r"^[A-Za-z0-9._/\-]{1,100}$")


class ToolError(Exception):
    """Raised when a tool call breaks a safety rule."""


def _is_protected(rel: Path) -> bool:
    if any(p in PROTECTED_DIRS for p in rel.parts):
        return True
    name = rel.name.lower()
    return name.startswith(".env") or rel.suffix.lower() in PROTECTED_SUFFIXES


def _git(root: Path, *args: str, timeout: int = 60) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, timeout=timeout)


def _safe_ref(ref: str) -> str:
    """Branch or commit names only: no options (leading '-'), spaces or shell characters."""
    if not SAFE_REF.match(ref) or ref.startswith("-") or ".." in ref:
        raise ToolError(f"'{ref}' is not a valid branch or commit name")
    return ref


def _truncate(text: str, limit: int = MAX_DIFF_CHARS) -> str:
    return text if len(text) <= limit else text[:limit] + f"\n… (diff truncated at {limit} characters)"


def make_tools(workspace: str | Path, mode: str) -> list[Callable]:
    """Return the tool functions for ``mode`` bound to ``workspace``."""
    if mode not in MODES:
        raise ValueError(f"mode must be one of {sorted(MODES)}")
    root = Path(workspace).resolve()
    if not root.is_dir():
        raise ValueError(f"workspace does not exist: {root}")
    prefix = BRANCH_PREFIX.get(mode)

    def resolve(path: str) -> Path:
        target = (root / path).resolve()
        if target != root and root not in target.parents:
            raise ToolError(f"'{path}' is outside the workspace")
        rel = target.relative_to(root)
        if rel.parts and _is_protected(rel):
            raise ToolError(f"'{path}' is protected (secrets, keys or .git)")
        return target

    def own_repo() -> None:
        if not (root / ".git").exists():
            raise ToolError("the workspace is not its own git repository; run 'git init' in it first")

    def current_branch() -> str:
        return _git(root, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()

    def require_work_branch() -> None:
        own_repo()
        if not current_branch().startswith(prefix):
            raise ToolError(f"create a {prefix}* branch with git_create_branch before changing files or committing")

    # ---------- read-only tools (every mode) ----------
    def list_files(
        path: Annotated[str, Field(description="Folder to list, relative to the workspace root, e.g. '.' or 'src'")] = ".",
    ) -> str:
        """List files under a folder of the workspace, recursively, one relative path per line."""
        base = resolve(path)
        if not base.is_dir():
            raise ToolError(f"'{path}' is not a folder")
        out: list[str] = []
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = sorted(d for d in dirnames if d not in SKIP_IN_LISTING)
            for f in sorted(filenames):
                rel = (Path(dirpath) / f).relative_to(root)
                if not _is_protected(rel):
                    out.append(rel.as_posix())
                if len(out) >= MAX_LIST_ENTRIES:
                    return "\n".join(out) + f"\n… (stopped at {MAX_LIST_ENTRIES} entries)"
        return "\n".join(out) or "(empty)"

    def read_file(
        path: Annotated[str, Field(description="File to read, relative to the workspace root")],
    ) -> str:
        """Read a text file from the workspace."""
        target = resolve(path)
        if not target.is_file():
            raise ToolError(f"'{path}' is not a file")
        return target.read_bytes()[:MAX_READ_BYTES].decode("utf-8", errors="replace")

    def git_log(
        max_count: Annotated[int, Field(description="How many recent commits to show", ge=1, le=50)] = 10,
    ) -> str:
        """Show recent commits in the workspace (one line each)."""
        own_repo()
        res = _git(root, "log", f"--max-count={max_count}", "--oneline", "--decorate")
        return res.stdout.strip() or res.stderr.strip() or "(no commits yet)"

    # ---------- write tool, scoped per mode ----------
    def write_file(
        path: Annotated[str, Field(description="File to create or overwrite, relative to the workspace root")],
        content: Annotated[str, Field(description="The complete new content of the file")],
    ) -> str:
        """Create or overwrite a text file in the workspace."""
        target = resolve(path)
        rel = target.relative_to(root)
        folder = WRITE_ONLY_UNDER.get(mode)
        if folder and (not rel.parts or rel.parts[0] != folder):
            raise ToolError(f"in {mode} mode you can only write files under {folder}/")
        if prefix:
            require_work_branch()
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return f"wrote {rel.as_posix()} ({len(content)} characters)"

    tools: list[Callable] = [list_files, read_file, git_log, write_file]
    if mode == "plan":
        return tools

    # ---------- diff tools (implement, autobuild, review) ----------
    def git_diff(
        base: Annotated[str, Field(description="Base branch or commit, e.g. 'main'. Leave empty for uncommitted changes.")] = "",
        head: Annotated[str, Field(description="Branch or commit to compare against base, e.g. 'feature/login'. Defaults to the current branch.")] = "",
    ) -> str:
        """Show a unified diff: uncommitted changes, or what `head` changes compared with `base`."""
        own_repo()
        if not base:
            res = _git(root, "diff", "HEAD", "--")
        else:
            rng = f"{_safe_ref(base)}...{_safe_ref(head) if head else 'HEAD'}"
            res = _git(root, "diff", rng, "--")
        if res.returncode != 0:
            raise ToolError(res.stderr.strip())
        return _truncate(res.stdout) or "(no differences)"

    if mode == "review":
        def pr_diff(
            number: Annotated[int, Field(description="Pull request number on GitHub", ge=1)],
        ) -> str:
            """Fetch a GitHub pull request's title, description and diff with the GitHub CLI (gh)."""
            if not shutil.which("gh"):
                raise ToolError("the GitHub CLI (gh) is not installed; review a local branch with git_diff instead")
            view = subprocess.run(["gh", "pr", "view", str(int(number)), "--json", "title,body,baseRefName,headRefName"],
                                  cwd=root, capture_output=True, text=True, timeout=60)
            diff = subprocess.run(["gh", "pr", "diff", str(int(number))], cwd=root, capture_output=True, text=True, timeout=120)
            if diff.returncode != 0:
                raise ToolError(diff.stderr.strip() or "could not fetch the pull request")
            return f"PULL REQUEST #{number}\n{view.stdout.strip()}\n\nDIFF\n{_truncate(diff.stdout)}"

        return tools + [git_diff, pr_diff]

    # ---------- build tools (implement, autobuild) ----------
    def git_create_branch(
        name: Annotated[str, Field(description=f"Branch name; must start with '{prefix}'")],
    ) -> str:
        """Create and switch to a new work branch. The working tree must be clean."""
        own_repo()
        _safe_ref(name)
        if not name.startswith(prefix):
            raise ToolError(f"branch name must start with '{prefix}'")
        if _git(root, "status", "--porcelain").stdout.strip():
            raise ToolError("the working tree has uncommitted changes; a person must commit or stash them first")
        res = _git(root, "checkout", "-b", name)
        if res.returncode != 0:
            raise ToolError(res.stderr.strip())
        return f"on new branch {name}"

    def git_commit(
        message: Annotated[str, Field(description="Commit message, e.g. 'T1: add due dates'")],
    ) -> str:
        """Stage all changes in the workspace and commit them on the current work branch."""
        require_work_branch()
        _git(root, "add", "-A")
        res = _git(root, "commit", "-m", message)
        if res.returncode != 0:
            return res.stdout.strip() or res.stderr.strip()
        return res.stdout.strip().splitlines()[0]

    def git_restore() -> str:
        """Undo all uncommitted changes on the current work branch."""
        require_work_branch()
        _git(root, "restore", "--staged", "--worktree", ".")
        _git(root, "clean", "-fd")
        return "uncommitted changes discarded"

    def run_tests() -> str:
        """Run the project's test command (TEST_COMMAND) in the workspace and return the result."""
        cmd = os.environ.get("TEST_COMMAND", "python -m unittest discover -s tests")
        try:
            res = subprocess.run(shlex.split(cmd), cwd=root, capture_output=True, text=True, timeout=600)
        except subprocess.TimeoutExpired:
            return "FAILED: tests timed out after 10 minutes"
        tail = (res.stdout + res.stderr).strip()[-4000:]
        verdict = "PASSED" if res.returncode == 0 else f"FAILED (exit code {res.returncode})"
        return f"{verdict}\n{tail}"

    return tools + [git_diff, git_create_branch, git_commit, git_restore, run_tests]
