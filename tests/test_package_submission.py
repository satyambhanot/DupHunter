"""Tests for scripts/package_submission.py."""

import importlib.util
import sys
import zipfile
from pathlib import Path

import pytest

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


GOOD = {"Satyam": "11111111", "Iesrat": "22222222", "Navjot": "33333333", "Jubayer": "44444444"}


def _root(tmp_path, ucids=GOOD):
    report = tmp_path / "docs" / "report"
    report.mkdir(parents=True)
    if ucids is not None:
        lines = [f"\\def\\ucid{k}{{{v}}}" for k, v in ucids.items()]
        (report / "private_info.tex").write_text("\n".join(lines) + "\n")
    for name in ("main.pdf", "main_submission.pdf"):
        (report / name).write_bytes(b"%PDF")
    return tmp_path


def _text(monkeypatch, with_ids):
    names = "\n".join(ps.TEAM.values())
    ids = "\n".join(GOOD.values()) if with_ids else ""
    monkeypatch.setattr(ps, "pdf_text", lambda path: names + "\n" + ids)


def test_private_mode_selects_the_private_pdf(tmp_path, monkeypatch):
    root = _root(tmp_path)
    _text(monkeypatch, with_ids=True)
    assert ps.select_report("private", root).name == "main_submission.pdf"


def test_private_mode_needs_the_config(tmp_path, monkeypatch):
    root = _root(tmp_path, ucids=None)
    _text(monkeypatch, with_ids=True)
    with pytest.raises(SystemExit, match="private_info.tex is missing"):
        ps.select_report("private", root)


@pytest.mark.parametrize("bad", ["00000000", "12ab", "", "1234567890123"])
def test_private_mode_rejects_placeholder_or_malformed_ucids(tmp_path, monkeypatch, bad):
    root = _root(tmp_path, ucids={**GOOD, "Navjot": bad})
    _text(monkeypatch, with_ids=True)
    with pytest.raises(SystemExit, match="ucidNavjot"):
        ps.select_report("private", root)


def test_private_mode_rejects_duplicate_ucids(tmp_path, monkeypatch):
    root = _root(tmp_path, ucids={**GOOD, "Navjot": GOOD["Iesrat"]})
    _text(monkeypatch, with_ids=True)
    with pytest.raises(SystemExit, match="same UCID"):
        ps.select_report("private", root)


def test_private_mode_rejects_a_pdf_without_ucids(tmp_path, monkeypatch):
    root = _root(tmp_path)
    _text(monkeypatch, with_ids=False)
    with pytest.raises(SystemExit, match="lacks"):
        ps.select_report("private", root)


def test_private_mode_needs_the_private_pdf(tmp_path, monkeypatch):
    root = _root(tmp_path)
    (root / "docs/report/main_submission.pdf").unlink()
    _text(monkeypatch, with_ids=True)
    with pytest.raises(SystemExit, match="main_submission.pdf is missing"):
        ps.select_report("private", root)


def test_public_mode_needs_no_ucids(tmp_path, monkeypatch):
    root = _root(tmp_path, ucids=None)
    _text(monkeypatch, with_ids=False)
    assert ps.select_report("public", root).name == "main.pdf"


def test_public_mode_rejects_a_pdf_with_a_ucid(tmp_path, monkeypatch):
    root = _root(tmp_path)
    _text(monkeypatch, with_ids=True)
    with pytest.raises(SystemExit, match="contains the UCID"):
        ps.select_report("public", root)


def test_unknown_mode_is_refused(tmp_path):
    with pytest.raises(SystemExit, match="unknown mode"):
        ps.select_report("draft", _root(tmp_path))


def _zip(path, files):
    with zipfile.ZipFile(path, "w") as zf:
        for name, data in files.items():
            zf.writestr(name, data)
    return path


def test_code_zip_without_private_content_passes(tmp_path):
    root = _root(tmp_path)
    ps.check_code_zip(_zip(tmp_path / "ok.zip", {"c/README.md": "hello"}), root)


@pytest.mark.parametrize(
    ("files", "message"),
    [
        ({"c/docs/report/private_info.tex": "x"}, "private file"),
        ({"c/docs/report/main_submission.pdf": "x"}, "private file"),
        ({"c/notes.txt": "id 22222222"}, "contains a UCID"),
    ],
)
def test_code_zip_with_private_content_fails(tmp_path, files, message):
    root = _root(tmp_path)
    with pytest.raises(SystemExit, match=message):
        ps.check_code_zip(_zip(tmp_path / "bad.zip", files), root)
