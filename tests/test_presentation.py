"""Unit tests for presentation deck and rehearsal artifacts (Issue #23)."""

import re
import zipfile
from pathlib import Path

import pytest


def _slides(content: str) -> list[str]:
    """The slides of the Marp deck: the parts between ``---`` lines, without the front matter."""
    parts = [s.strip() for s in content.split("\n---\n") if s.strip()]
    return parts[1:] if parts and parts[0].startswith("---") else parts


def test_deck_slide_count_at_most_18():
    """Verify deck has at most 18 slides (the title slide counts)."""
    deck_md = Path("docs/slides/deck.md")
    assert deck_md.exists(), "docs/slides/deck.md must exist"

    slides = _slides(deck_md.read_text(encoding="utf-8"))
    assert len(slides) <= 18, f"Expected at most 18 slides, got {len(slides)}"
    assert len(slides) >= 12, f"Expected at least 12 slides, got {len(slides)}"


def test_allocated_times_run_without_a_gap_and_last_15_to_20_minutes():
    """The presentation is 15 to 20 minutes (guideline Section 8): the slide times add up."""
    text = Path("docs/slides/deck.md").read_text(encoding="utf-8")
    spans = re.findall(r"Allocated Time: (\d+):(\d{2}) - (\d+):(\d{2})", text)
    assert spans, "no 'Allocated Time' comments in deck.md"
    seconds = [(int(a) * 60 + int(b), int(c) * 60 + int(d)) for a, b, c, d in spans]
    assert seconds[0][0] == 0, "the first slide starts at 0:00"
    for (_, end), (start, _) in zip(seconds, seconds[1:], strict=False):
        assert start == end, f"gap or overlap in the allocated times at {end // 60}:{end % 60:02d}"
    total = seconds[-1][1]
    assert 15 * 60 <= total <= 20 * 60, f"the deck is timed at {total // 60}:{total % 60:02d}"


def test_every_member_presents_and_contributions_are_a_slide():
    """All four members present, and one slide lists the contributions (guideline item 12)."""
    text = Path("docs/slides/deck.md").read_text(encoding="utf-8")
    for name in ("Satyam Bhanot", "Iesrat Jahan", "Navjot Singh Shienh", "Md Jubayer Khan"):
        assert f"Presenter: {name}" in text, f"{name} presents no slide"
    assert "Individual Contributions" in text
    assert "Future Work" in text


def test_speaker_scripts_cover_every_slide():
    """A draft script exists for the title and each numbered slide."""
    deck = Path("docs/slides/deck.md").read_text(encoding="utf-8")
    scripts = Path("docs/presentation/speaker_scripts.md").read_text(encoding="utf-8")
    numbered = re.findall(r"^## (\d+)\. ", deck, re.M)
    assert numbered, "no numbered slides in deck.md"
    for number in numbered:
        assert f"## Slide {number}:" in scripts, f"no script for slide {number}"


def test_all_12_guideline_section_8_items_mapped():
    """Verify all 12 required content items of guideline Section 8 are covered."""
    deck_md = Path("docs/slides/deck.md").read_text(encoding="utf-8")

    expected_keywords = [
        "Problem Formulation",  # Item 1: Motivation & problem
        "Big Data",  # Item 2: Big Data 5 Vs
        "Answer Key",  # Item 3: Dataset & Ground truth
        "Evaluation",  # Item 4: Evaluation methodology
        "Distributed Similarity",  # Item 5: Architecture
        "Shingling",  # Item 6: Shingling (E1)
        "MinHash",  # Item 7: MinHash (E2)
        "LSH",  # Item 8: LSH & S-curves (E3)
        "Big-Bucket",  # Item 9: Big buckets (E7)
        "Tag Blocking",  # Item 10: Blocking & re-ranking (E6/E4)
        "Cluster Topology",  # Item 11: Cluster setup & baselines (E5)
        "Scalability",  # Item 12: Scalability & conclusions (E8)
    ]

    for kw in expected_keywords:
        assert kw.lower() in deck_md.lower(), f"Keyword '{kw}' missing from presentation deck"


def test_slide_packs_that_exist_are_not_empty():
    """Each slide pack is written by its owner; the ones that are in the repository have content.

    A missing pack is not a failure here: the packs arrive in their own pull requests.
    """
    for pack in Path("docs/slides").glob("ws[1-4]_*.md"):
        assert len(pack.read_text(encoding="utf-8").strip()) > 100, f"{pack} is empty"


def _cited_result_paths(text: str) -> list[tuple[str, str]]:
    """``(line, path)`` for every ``results/...`` path named in the text, on lines without TODO."""
    found = []
    for line in text.splitlines():
        if "TODO" in line:
            continue
        for match in re.finditer(r"results/[A-Za-z0-9_./\\-]+", line.replace("\\_", "_")):
            found.append((line.strip(), match.group(0).rstrip(".,)")))
    return found


@pytest.mark.parametrize("name", ["deck.md", "deck.tex", "README.md"])
def test_every_cited_result_exists(name):
    """A number or figure is cited only when the file behind it is in the repository."""
    text = Path("docs/slides", name).read_text(encoding="utf-8")
    missing = [path for _, path in _cited_result_paths(text) if not Path(path).exists()]
    assert not missing, f"{name} cites results that do not exist: {sorted(set(missing))}"


def test_deck_has_no_unsourced_experiment_numbers():
    """Results of E5 to E8 are placeholders until their runs are committed."""
    text = Path("docs/slides/deck.md").read_text(encoding="utf-8")
    for experiment, folder in (("E5", "e5_baselines"), ("E7", "e7_buckets"), ("E8", "e8_scaling")):
        if not Path("results", folder).exists():
            assert "TODO" in text, f"{experiment} has no results yet, so the deck needs a TODO"


def test_slides_readme_has_rehearsal_and_qa_defense():
    """Verify docs/slides/README.md covers timetable, results tracing, and Q&A."""
    readme_path = Path("docs/slides/README.md")
    assert readme_path.exists(), "docs/slides/README.md must exist"

    text = readme_path.read_text(encoding="utf-8")
    assert "Rehearsal Timetable" in text
    assert "Results Tracing Matrix" in text
    assert "Q&A Technical Defense Guide" in text
    # Verify the 5 required tech note topics
    assert "LSH settings" in text or "b=32, r=4" in text
    assert "S-curve" in text
    assert "Big buckets" in text or "big buckets" in text
    assert "speedup" in text.lower()
    assert "precision" in text.lower()


def test_powerpoint_deck_has_every_slide_with_speaker_notes():
    """deck.pptx (the file to present) has the same number of slides as deck.md, each with notes."""
    expected = len(_slides(Path("docs/slides/deck.md").read_text(encoding="utf-8")))
    with zipfile.ZipFile("docs/presentation/deck.pptx") as deck:
        names = deck.namelist()
        slides = [n for n in names if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)]
        notes = [n for n in names if re.fullmatch(r"ppt/notesSlides/notesSlide\d+\.xml", n)]
    assert len(slides) == expected, f"deck.pptx has {len(slides)} slides, deck.md has {expected}"
    assert len(notes) == expected, "every slide of deck.pptx needs speaker notes"
