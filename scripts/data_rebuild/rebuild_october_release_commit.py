#!/usr/bin/env python3
"""Rebuild the original October 2026 release commit 0bd713d from this repository's files.

Several checks run the unchanged original scripts against a clean checkout of commit
0bd713d97e8d519df5700ef473da34aba4495223. That commit's history is not public, but every
file in it is held here byte for byte: 189 at their original paths, two (README.md and
documentation/README.md) as preserved copies under documentation/previous_october_release/,
and .gitignore under provenance/october_2026_release_0bd713d/.

This script writes those files into a new Git repository, checks every file against the
recorded blob hash, recreates the commit from its recorded raw object, and fails unless
the tree and commit SHAs are exactly the original ones. It uses only the standard library
and the git command.

Usage: python scripts/data_rebuild/rebuild_october_release_commit.py TARGET_DIR
"""
from __future__ import annotations

import hashlib
import subprocess
import sys
from pathlib import Path

COMMIT = "0bd713d97e8d519df5700ef473da34aba4495223"
TREE = "cd1f1d162ef81a0f1bb9712e3360102b95dc92f1"
REPO = Path(__file__).resolve().parents[2]
RECORD = REPO / "provenance/october_2026_release_0bd713d"
# Files whose current version differs from the release; their release bytes are kept here.
PRESERVED = {
    "README.md": "documentation/previous_october_release/README_2026-10-29.md",
    "documentation/README.md": "documentation/previous_october_release/documentation__README_2026-10-29.md",
    ".gitignore": "provenance/october_2026_release_0bd713d/gitignore",
}


def blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def git(target: Path, *args: str, data: bytes | None = None) -> str:
    result = subprocess.run(["git", "-C", str(target), *args], input=data,
                            capture_output=True, check=True)
    return result.stdout.decode().strip()


def main(target: Path) -> None:
    if target.exists() and any(target.iterdir()):
        raise SystemExit(f"Target must be new or empty: {target}")
    entries = []
    for line in (RECORD / "tree_listing.txt").read_text(encoding="utf-8").splitlines():
        meta, path = line.split("\t", 1)
        mode, kind, sha = meta.split()
        if kind != "blob" or mode not in ("100644", "100755"):
            raise SystemExit(f"Unexpected tree entry: {line}")
        entries.append((mode, sha, path))

    target.mkdir(parents=True, exist_ok=True)
    git(target, "init", "-q")
    for mode, sha, path in entries:
        data = (REPO / PRESERVED.get(path, path)).read_bytes()
        if blob_sha(data) != sha:
            raise SystemExit(f"{path}: content differs from the release (expected blob {sha})")
        out = target / path
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(data)
        out.chmod(0o755 if mode == "100755" else 0o644)

    git(target, "add", "-A", "-f")
    tree = git(target, "write-tree")
    if tree != TREE:
        raise SystemExit(f"Tree {tree} does not match the release tree {TREE}")
    commit = git(target, "hash-object", "-t", "commit", "-w", "--stdin",
                 data=(RECORD / "commit_object.txt").read_bytes())
    if commit != COMMIT:
        raise SystemExit(f"Commit {commit} does not match the release commit {COMMIT}")
    git(target, "update-ref", "--no-deref", "HEAD", COMMIT)
    git(target, "reset", "-q")
    if git(target, "rev-parse", "HEAD") != COMMIT or git(target, "status", "--porcelain"):
        raise SystemExit("Rebuilt checkout is not a clean copy of the release commit")
    print(f"Rebuilt release commit {COMMIT} ({len(entries)} files) in {target}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(Path(sys.argv[1]).resolve())
