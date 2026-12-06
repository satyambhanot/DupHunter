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


# ---- supplementary guides (--guides) ----------------------------------------------------------


def _guide_text(monkeypatch, text):
    monkeypatch.setattr(ps, "pdf_text", lambda path: text)


def test_guide_names_are_the_two_hand_in_files():
    assert ps.guide_names() == [
        "DupHunter_Group4_Evaluation_Guide.pdf",
        "DupHunter_Group4_Execution_Guide.pdf",
    ]


def test_clean_guide_passes(tmp_path, monkeypatch):
    pdf = tmp_path / "g.pdf"
    pdf.write_bytes(b"%PDF")
    _guide_text(monkeypatch, "DupHunter: Evaluation Guide\nuse <MASTER_IP> and data/raw")
    ps.check_guide(pdf, "Evaluation Guide", ["11111111"])


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("DupHunter: Execution Guide", "title not found"),
        ("Evaluation Guide student 11111111", "contains a UCID"),
        ("Evaluation Guide at 192.168.50.10", "private network address"),
        ("Evaluation Guide at 10.0.3.7", "private network address"),
        ("Evaluation Guide in /Users/someone/work", "machine path"),
    ],
)
def test_bad_guide_content_is_refused(tmp_path, monkeypatch, text, message):
    pdf = tmp_path / "g.pdf"
    pdf.write_bytes(b"%PDF")
    _guide_text(monkeypatch, text)
    with pytest.raises(SystemExit, match=message):
        ps.check_guide(pdf, "Evaluation Guide", ["11111111"])


def test_missing_or_empty_guide_is_refused(tmp_path):
    with pytest.raises(SystemExit, match="missing or empty"):
        ps.check_guide(tmp_path / "none.pdf", "Evaluation Guide")
    (tmp_path / "empty.pdf").write_bytes(b"")
    with pytest.raises(SystemExit, match="missing or empty"):
        ps.check_guide(tmp_path / "empty.pdf", "Evaluation Guide")


def test_damaged_guide_is_refused(tmp_path):
    pdf = tmp_path / "g.pdf"
    pdf.write_bytes(b"this is not a pdf")
    with pytest.raises(SystemExit, match="not a readable PDF"):
        ps.check_guide(pdf, "Evaluation Guide")


def test_build_failure_is_reported(tmp_path):
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts" / "build_guides.sh").write_text("echo no latex engine >&2\nexit 3\n")
    with pytest.raises(SystemExit, match="building the supplementary guides failed"):
        ps.build_guides(tmp_path)
    with pytest.raises(SystemExit, match="build_guides.sh is missing"):
        ps.build_guides(tmp_path / "elsewhere")


def _zip_with(path, names):
    with zipfile.ZipFile(path, "w") as zf:
        for name in names:
            zf.writestr(f"DupHunter_Group4_Code/{name}", "x")


def test_code_zip_must_carry_the_guide_sources(tmp_path):
    good = tmp_path / "good.zip"
    _zip_with(good, ps.GUIDE_SOURCES)
    ps.check_guide_sources(good)
    bad = tmp_path / "bad.zip"
    _zip_with(bad, ps.GUIDE_SOURCES[:-1])
    with pytest.raises(SystemExit, match="lacks the guide sources: scripts/build_guides.sh"):
        ps.check_guide_sources(bad)


def test_guide_sources_exist_and_are_public_safe():
    for rel in ps.GUIDE_SOURCES:
        path = ROOT / rel
        assert path.is_file(), rel
        text = path.read_text()
        assert not ps.PRIVATE_ADDRESS.search(text), rel
        assert not ps.MACHINE_PATH.search(text), rel


def test_verify_with_guides_needs_both_in_the_manifest(tmp_path, capsys):
    (tmp_path / "a.txt").write_text("one")
    ps.write_manifest(tmp_path)
    assert ps.main(["--verify", "--out", str(tmp_path)]) == 0
    assert ps.main(["--verify", "--guides", "--out", str(tmp_path)]) == 1
    assert "Evaluation_Guide.pdf (not in the manifest)" in capsys.readouterr().out
    for name in ps.guide_names():
        (tmp_path / name).write_bytes(b"%PDF")
    ps.write_manifest(tmp_path)
    assert ps.main(["--verify", "--guides", "--out", str(tmp_path)]) == 0
