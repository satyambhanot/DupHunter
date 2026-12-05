#!/usr/bin/env python3
"""Assemble the files for the D2L hand-in from the current commit.

Usage (from the repository root, after ``scripts/build_report.sh``)::

    python scripts/package_submission.py             # writes data/final_submission/
    python scripts/package_submission.py --verify    # checks the manifest of an existing folder

It writes the code archive (tracked files only, without ``data/``), the code-link note with the
commit it was built from, a copy of the report PDF and of the slides, and
``SUBMISSION_MANIFEST.sha256``. The data archive ``DupHunter_Group4_Data.zip`` is built from the
local data folder and is not recreated here; if it is already in the output folder it is added
to the manifest.
The slides for upload carry the student numbers, which are not committed; put the numbered
copy of the deck into the folder yourself (see docs/submission_checklist.md).
"""

import argparse
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "DupHunter_Group4"
REPO_URL = "https://github.com/satyambhanot/DupHunter"
MANIFEST = "SUBMISSION_MANIFEST.sha256"


def git(*args: str, cwd: Path = ROOT) -> str:
    """Output of a git command in the repository."""
    return subprocess.run(
        ["git", *args], cwd=cwd, capture_output=True, text=True, check=True
    ).stdout.strip()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def code_link_text(commit: str, branch: str) -> str:
    """The note for the code hand-in; it names the commit the archive was built from."""
    return (
        f"Repository: {REPO_URL}\n"
        f"Branch: {branch}\n"
        f"Commit: {commit}\n"
        "The archive DupHunter_Group4_Code.zip contains exactly this commit without data/.\n"
    )


def write_manifest(out: Path) -> list[str]:
    """Hash every file in ``out`` (except the manifest) into ``SUBMISSION_MANIFEST.sha256``."""
    lines = [
        f"{sha256(p)}  {p.name}"
        for p in sorted(out.iterdir())
        if p.is_file() and p.name != MANIFEST
    ]
    (out / MANIFEST).write_text("\n".join(lines) + "\n")
    return lines


def verify_manifest(out: Path) -> list[str]:
    """Names of files that are missing or whose hash differs from the manifest."""
    problems = []
    for line in (out / MANIFEST).read_text().splitlines():
        digest, name = line.split("  ", 1)
        path = out / name
        if not path.is_file() or sha256(path) != digest:
            problems.append(name)
    return problems


def package(out: Path) -> list[str]:
    """Build the archive and notes for the current commit; returns the manifest lines."""
    if git("status", "--porcelain", "--untracked-files=no"):
        raise SystemExit("the working tree has uncommitted changes; commit them first")
    commit = git("rev-parse", "HEAD")
    branch = git("branch", "--show-current") or "(detached HEAD)"
    out.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "git",
            "archive",
            "--format=zip",
            f"--prefix={PREFIX}_Code/",
            "-o",
            str(out / f"{PREFIX}_Code.zip"),
            "HEAD",
            ".",
            ":(exclude)data",
        ],
        cwd=ROOT,
        check=True,
    )
    (out / f"{PREFIX}_Code_Link.txt").write_text(code_link_text(commit, branch))
    report = ROOT / "docs/report/main.pdf"
    if not report.exists():
        raise SystemExit("docs/report/main.pdf is missing; run scripts/build_report.sh first")
    shutil.copy2(report, out / f"{PREFIX}_Final_Report.pdf")
    numbered = out / f"{PREFIX}_Presentation.pptx"
    if not numbered.exists():
        shutil.copy2(ROOT / "docs/presentation/deck.pptx", numbered)
    return write_manifest(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "data/final_submission")
    parser.add_argument("--verify", action="store_true", help="check an existing manifest")
    args = parser.parse_args(argv)
    if args.verify:
        problems = verify_manifest(args.out)
        print("manifest OK" if not problems else "mismatch: " + ", ".join(problems))
        return 1 if problems else 0
    for line in package(args.out):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
