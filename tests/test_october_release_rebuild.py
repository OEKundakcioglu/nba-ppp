"""The original October release commit can be rebuilt exactly from this repository's files."""
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts/data_rebuild/rebuild_october_release_commit.py"
COMMIT = "0bd713d97e8d519df5700ef473da34aba4495223"


def test_rebuilds_exact_release_commit(tmp_path):
    target = tmp_path / "release"
    subprocess.run([sys.executable, str(SCRIPT), str(target)], check=True, capture_output=True)
    head = subprocess.run(["git", "-C", str(target), "rev-parse", "HEAD"],
                          check=True, capture_output=True, text=True).stdout.strip()
    status = subprocess.run(["git", "-C", str(target), "status", "--porcelain"],
                            check=True, capture_output=True, text=True).stdout
    assert head == COMMIT
    assert status == ""
    assert len(list((target).rglob("*"))) > 192


def test_refuses_non_empty_target(tmp_path):
    (tmp_path / "existing.txt").write_text("x")
    result = subprocess.run([sys.executable, str(SCRIPT), str(tmp_path)], capture_output=True, text=True)
    assert result.returncode != 0
    assert "must be new or empty" in result.stderr
