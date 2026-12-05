"""One list of what to skip, shared by `scan` and `seed-ledger`, so the ledger never plans work on a file the scanner skips.

Python 3.7+ standard library only. No network.
"""
import os
import re

from secret_names import is_secret_name

SKIP_DIRS = {".git", "__pycache__", ".encryption-audit", ".tox", ".mypy_cache"}
# Skipped by default, and listed in the report: vendored or generated folders.
VENDORED_DIRS = {"node_modules", "vendor", "third_party", "third-party", "bower_components", "dist", "build", "target",
                 ".venv", "venv", "Pods", ".gradle",
                 # build output of common frameworks: compiled copies of dependencies, not the project's own code
                 ".next", ".nuxt", ".svelte-kit", ".turbo", ".vercel", ".angular", ".parcel-cache", ".output"}
# Editor settings, test reports and coverage output: generated or personal files, not code the project ships.
TOOL_OUTPUT_DIRS = {".vscode", ".idea", ".fleet", "test-results", "playwright-report", "coverage", ".nyc_output",
                    ".pytest_cache", ".ruff_cache", ".cache", "htmlcov", "storybook-static"}
# Folders where coding agents keep installed skills and rules. Their reference text talks about cryptography
# but is not code the project ships, so scanning it only adds documentation noise.
AGENT_TOOL_DIRS = {".agents", ".cursor", ".codex", ".gemini", ".windsurf"}
GENERATED_NAME = re.compile(r"(?i)(\.min\.(js|css)$|_pb2(_grpc)?\.py$|\.pb\.go$|\.generated\.|\.g\.dart$|\.designer\.cs$)")


def is_own_skill(folder):
    """True for a folder that holds this skill's own SKILL.md. When the skill is copied into a project, its rule tables
    and docs name every weak algorithm on purpose and must not be scanned as the project's code."""
    try:
        with open(os.path.join(folder, "SKILL.md"), encoding="utf-8", errors="replace") as fh:
            head = fh.read(600)
    except OSError:
        return False
    return bool(re.search(r"(?m)^name:\s*encryption-audit\s*$", head))


def dir_skip_reason(parent, name, full, extra_skip=(), out=None):
    """Why a folder is not entered, or None. Returns (reason, quiet): quiet=True means it is not worth listing."""
    if os.path.islink(full):
        return "symbolic link (never followed)", False
    if name in SKIP_DIRS or name in extra_skip or (out and os.path.abspath(full) == out):
        return "", True
    if is_own_skill(full):
        return "this skill's own files", False
    if name in VENDORED_DIRS:
        return "vendored or generated folder", False
    if name in TOOL_OUTPUT_DIRS:
        return "editor, test-report or cache folder (not project code)", False
    if name in AGENT_TOOL_DIRS or (name == "skills" and os.path.basename(parent) == ".claude"):
        return "coding-agent skills and rules folder (not project code)", False
    return None


def walk_files(root, out=None, extra_skip=(), skip_secrets=False, on_skip=None):
    """Yields (rel, full_path) for every file the scanner will consider, in a stable order.
    on_skip(rel, reason) is called for each folder or file that is skipped and worth listing."""
    root = os.path.abspath(root)
    out = os.path.abspath(out) if out else None
    note = on_skip or (lambda rel, reason: None)

    def rel_of(p):
        return os.path.relpath(p, root).replace(os.sep, "/")
    result = []
    for d, dirs, names in os.walk(root):
        keep = []
        for x in sorted(dirs):
            full = os.path.join(d, x)
            why = dir_skip_reason(d, x, full, extra_skip, out)
            if why is None:
                keep.append(x)
            elif not why[1]:
                note(rel_of(full) + ("" if os.path.islink(full) else "/"), why[0])
        dirs[:] = keep
        for n in sorted(names):
            p = os.path.join(d, n)
            rel = rel_of(p)
            if os.path.islink(p):
                note(rel, "symbolic link (never followed)")
                continue
            if skip_secrets and is_secret_name(rel):
                note(rel, "secret-looking file name (never opened: --skip-secret-files)")
                continue
            if GENERATED_NAME.search(n.lower()):
                note(rel, "generated file")
                continue
            result.append((rel, p))
    return result


def path_in_skipped_dir(rel):
    """True when a repository-relative path sits inside a folder that walk_files never enters (by folder name).
    Used on findings.json written by an older scanner, so a stale finding cannot create a unit for a skipped place."""
    parts = rel.split("/")
    for i, x in enumerate(parts[:-1]):
        if x in SKIP_DIRS or x in VENDORED_DIRS or x in TOOL_OUTPUT_DIRS or x in AGENT_TOOL_DIRS:
            return True
        if x == "skills" and i > 0 and parts[i - 1] == ".claude":
            return True
    return False
