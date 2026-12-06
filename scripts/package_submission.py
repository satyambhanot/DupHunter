#!/usr/bin/env python3
"""Assemble the files for the D2L hand-in from the current commit.

Usage (from the repository root, after ``scripts/build_report.sh``)::

    python scripts/package_submission.py                 # private (official) build
    python scripts/package_submission.py --mode public   # public build, no UCIDs needed
    python scripts/package_submission.py --guides        # adds the two supplementary guides
    python scripts/package_submission.py --verify        # checks the manifest of an existing folder

The report always becomes ``DupHunter_Group4_Final_Report.pdf``. ``--mode private`` (the default,
for D2L) needs ``docs/report/private_info.tex`` with the four real UCIDs and the PDF built with
``REPORT_PRIVATE=1 bash scripts/build_report.sh`` (``docs/report/main_submission.pdf``), and
checks that it names all four students with their UCIDs. ``--mode public`` copies
``docs/report/main.pdf`` and checks that it carries no UCID.

It writes the code archive (tracked files only, without ``data/``), the code-link note with the
commit it was built from, a copy of the report PDF and of the slides, and
``SUBMISSION_MANIFEST.sha256``. The data archive ``DupHunter_Group4_Data.zip`` is built from the
local data folder and is not recreated here; if it is already in the output folder it is added
to the manifest.
With ``--guides`` it also builds the Evaluation Guide and the Execution Guide from their LaTeX
sources in ``docs/guides`` (``scripts/build_guides.sh``), checks the PDFs, and adds them to the
folder and to the manifest as ``DupHunter_Group4_Evaluation_Guide.pdf`` and
``DupHunter_Group4_Execution_Guide.pdf``. The LaTeX sources travel in the code archive.
The slides for upload carry the student numbers, which are not committed; put the numbered
copy of the deck into the folder yourself (see docs/submission_checklist.md).
"""

import argparse
import hashlib
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "DupHunter_Group4"
REPO_URL = "https://github.com/satyambhanot/DupHunter"
MANIFEST = "SUBMISSION_MANIFEST.sha256"
PRIVATE_INFO = "docs/report/private_info.tex"
PUBLIC_REPORT = "docs/report/main.pdf"
PRIVATE_REPORT = "docs/report/main_submission.pdf"
# the private files that must never reach the code archive
PRIVATE_NAMES = ("private_info.tex", "main_submission.")
GUIDE_DIR = "docs/guides"
# source name -> (name in the hand-in, text that the compiled PDF must contain)
GUIDES = {
    "evaluation_guide": ("Evaluation_Guide", "Evaluation Guide"),
    "execution_guide": ("Execution_Guide", "Execution Guide"),
}
GUIDE_SOURCES = (
    *(f"{GUIDE_DIR}/{name}.tex" for name in GUIDES),
    f"{GUIDE_DIR}/guide_preamble.tex",
    f"{GUIDE_DIR}/README.md",
    "scripts/build_guides.sh",
)
# text that must not appear in a guide: private networks and machine paths
PRIVATE_ADDRESS = re.compile(
    r"\b(?:10\.\d{1,3}|192\.168|172\.(?:1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}\b"
)
MACHINE_PATH = re.compile(r"/Users/|/home/[a-z]|C:\\Users")
TEAM = {
    "Satyam": "Satyam Bhanot",
    "Iesrat": "Iesrat Jahan",
    "Navjot": "Navjot Singh Shienh",
    "Jubayer": "Md Jubayer Khan",
}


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


def private_ucids(root: Path = ROOT) -> dict[str, str]:
    """The four UCIDs from the private config, keyed by first name; exits clearly if unusable."""
    path = root / PRIVATE_INFO
    if not path.is_file():
        raise SystemExit(
            f"{PRIVATE_INFO} is missing: copy docs/report/private_info.example.tex and enter the "
            "four real UCIDs (see docs/report/README_BUILD.md), or package with --mode public"
        )
    text = path.read_text()
    found = {}
    for first in TEAM:
        match = re.search(rf"^\\def\\ucid{first}\{{([^}}]*)\}}", text, re.MULTILINE)
        value = match.group(1).strip() if match else ""
        if not re.fullmatch(r"\d{6,10}", value) or set(value) == {"0"}:
            raise SystemExit(
                f"{PRIVATE_INFO}: \\ucid{first} is missing, a placeholder or not digits"
            )
        found[first] = value
    if len(set(found.values())) != len(found):
        raise SystemExit(f"{PRIVATE_INFO}: two students share the same UCID")
    return found


def pdf_text(path: Path) -> str:
    """All the text of a PDF."""
    from pypdf import PdfReader

    return "\n".join(page.extract_text() or "" for page in PdfReader(str(path)).pages)


def select_report(mode: str, root: Path = ROOT) -> Path:
    """The compiled report for ``mode``, after checking that it matches the mode; exits if not."""
    if mode == "private":
        ucids = private_ucids(root)
        report = root / PRIVATE_REPORT
        if not report.is_file():
            raise SystemExit(
                f"{PRIVATE_REPORT} is missing: run REPORT_PRIVATE=1 bash scripts/build_report.sh"
            )
        text = pdf_text(report)
        missing = [n for n in TEAM.values() if n not in text]
        missing += [f"UCID of {first}" for first, ucid in ucids.items() if ucid not in text]
        if missing:
            raise SystemExit(f"{PRIVATE_REPORT} lacks: {', '.join(missing)}; rebuild it")
        return report
    if mode != "public":
        raise SystemExit(f"unknown mode {mode!r}: use private or public")
    report = root / PUBLIC_REPORT
    if not report.is_file():
        raise SystemExit(f"{PUBLIC_REPORT} is missing: run bash scripts/build_report.sh")
    if (root / PRIVATE_INFO).is_file():  # a public PDF built by mistake from the private config
        leaked = [f for f, u in private_ucids(root).items() if u in pdf_text(report)]
        if leaked:
            raise SystemExit(
                f"{PUBLIC_REPORT} contains the UCID of {', '.join(leaked)}; rebuild it"
            )
    return report


def check_code_zip(archive: Path, root: Path = ROOT) -> None:
    """Exit if the code archive holds a private file, or a UCID when the private config is known."""
    ucids = list(private_ucids(root).values()) if (root / PRIVATE_INFO).is_file() else []
    with zipfile.ZipFile(archive) as zf:
        for name in zf.namelist():
            base = name.rsplit("/", 1)[-1]
            if base.startswith(PRIVATE_NAMES):
                raise SystemExit(f"the code archive contains the private file {name}")
            data = zf.read(name) if not name.endswith("/") else b""
            if any(u.encode() in data for u in ucids):
                raise SystemExit(f"the code archive contains a UCID (in {name})")


def guide_names() -> list[str]:
    """The file names of the supplementary guides in the hand-in."""
    return [f"{PREFIX}_{label}.pdf" for label, _ in GUIDES.values()]


def build_guides(root: Path = ROOT) -> None:
    """Compile both guides from their LaTeX sources; exits with the reason if that fails."""
    script = root / "scripts" / "build_guides.sh"
    if not script.is_file():
        raise SystemExit("scripts/build_guides.sh is missing")
    result = subprocess.run(["bash", str(script)], cwd=root, capture_output=True, text=True)
    if result.returncode != 0:
        tail = "\n".join((result.stdout + result.stderr).strip().splitlines()[-12:])
        raise SystemExit(
            "building the supplementary guides failed (needs tectonic or pdflatex):\n" + tail
        )


def check_guide(pdf: Path, expect: str, ucids: list[str] | None = None) -> None:
    """Exit with a clear message unless ``pdf`` is a readable guide without private content."""
    if not pdf.is_file() or pdf.stat().st_size == 0:
        raise SystemExit(f"{pdf} is missing or empty: run bash scripts/build_guides.sh")
    try:
        text = pdf_text(pdf)
    except Exception as error:  # pypdf raises several error types for damaged files
        raise SystemExit(f"{pdf.name} is not a readable PDF: {error}") from error
    if expect not in text:
        raise SystemExit(f"{pdf.name} does not look like the {expect} (title not found)")
    if any(u in text for u in ucids or []):
        raise SystemExit(f"{pdf.name} contains a UCID")
    checks = ((PRIVATE_ADDRESS, "a private network address"), (MACHINE_PATH, "a machine path"))
    for pattern, what in checks:
        found = pattern.search(text)
        if found:
            raise SystemExit(f"{pdf.name} contains {what}: {found.group(0)!r}")


def check_guide_sources(archive: Path) -> None:
    """Exit unless the code archive carries the guides' LaTeX sources and build instructions."""
    with zipfile.ZipFile(archive) as zf:
        names = {n.split("/", 1)[1] for n in zf.namelist() if "/" in n}
    missing = [src for src in GUIDE_SOURCES if src not in names]
    if missing:
        raise SystemExit("the code archive lacks the guide sources: " + ", ".join(missing))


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


def package(out: Path, mode: str = "private", guides: bool = False) -> list[str]:
    """Build the archive and notes for the current commit; returns the manifest lines."""
    if git("status", "--porcelain", "--untracked-files=no"):
        raise SystemExit("the working tree has uncommitted changes; commit them first")
    report = select_report(mode)  # fails first, before anything is written
    if guides:
        build_guides(ROOT)
        ucids = list(private_ucids(ROOT).values()) if (ROOT / PRIVATE_INFO).is_file() else []
        for source, (_, expect) in GUIDES.items():
            check_guide(ROOT / GUIDE_DIR / f"{source}.pdf", expect, ucids)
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
    check_code_zip(out / f"{PREFIX}_Code.zip")
    if guides:
        check_guide_sources(out / f"{PREFIX}_Code.zip")
        for source, (label, _) in GUIDES.items():
            shutil.copy2(ROOT / GUIDE_DIR / f"{source}.pdf", out / f"{PREFIX}_{label}.pdf")
    (out / f"{PREFIX}_Code_Link.txt").write_text(code_link_text(commit, branch))
    shutil.copy2(report, out / f"{PREFIX}_Final_Report.pdf")
    numbered = out / f"{PREFIX}_Presentation.pptx"
    if not numbered.exists():
        shutil.copy2(ROOT / "docs/presentation/deck.pptx", numbered)
    return write_manifest(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "data/final_submission")
    parser.add_argument(
        "--mode",
        choices=["private", "public"],
        default="private",
        help="private: report with UCIDs (D2L); public: report without (default: private)",
    )
    parser.add_argument(
        "--guides",
        action="store_true",
        help="build the Evaluation and Execution Guides from LaTeX and add them to the package",
    )
    parser.add_argument("--verify", action="store_true", help="check an existing manifest")
    args = parser.parse_args(argv)
    if args.verify:
        problems = verify_manifest(args.out)
        if args.guides:
            lines = (args.out / MANIFEST).read_text().splitlines()
            listed = {line.split("  ", 1)[1] for line in lines}
            problems += [f"{n} (not in the manifest)" for n in guide_names() if n not in listed]
        print("manifest OK" if not problems else "mismatch: " + ", ".join(problems))
        return 1 if problems else 0
    for line in package(args.out, args.mode, args.guides):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
