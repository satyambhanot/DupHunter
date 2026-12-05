"""Tests for scripts/package_submission.py."""

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location(
    "package_submission", ROOT / "scripts" / "package_submission.py"
)
ps = importlib.util.module_from_spec(_spec)
sys.modules["package_submission"] = ps
_spec.loader.exec_module(ps)


def test_code_link_names_the_commit():
    text = ps.code_link_text("abc123", "dev")
    assert "Commit: abc123" in text and ps.REPO_URL in text


def test_manifest_detects_a_changed_file(tmp_path):
    (tmp_path / "a.txt").write_text("one")
    (tmp_path / "b.txt").write_text("two")
    assert len(ps.write_manifest(tmp_path)) == 2
    assert ps.verify_manifest(tmp_path) == []
    (tmp_path / "b.txt").write_text("changed")
    assert ps.verify_manifest(tmp_path) == ["b.txt"]
