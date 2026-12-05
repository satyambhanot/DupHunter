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


SPEAKERS = ("Satyam Bhanot", "Iesrat Jahan", "Md Jubayer Khan", "Navjot Singh Shienh")
NOTE_LABELS = [
    "Speaker:",
    "Estimated time:",
    "Section:",
    "Script:",
    "Animation cues:",
    "Transition:",
]


def _script_sections() -> list[tuple[str, str]]:
    """The (header, body) pairs of speaker_scripts.md that are slide scripts."""
    text = Path("docs/presentation/speaker_scripts.md").read_text(encoding="utf-8")
    sections = re.split(r"^## ", text, flags=re.M)[1:]
    return [
        (h, b)
        for h, _, b in (s.partition("\n") for s in sections)
        if h.startswith(("Title", "Slide"))
    ]


def _field(body: str, label: str) -> str:
    start = body.index(label) + len(label)
    nxt = [
        body.index(other) for other in NOTE_LABELS if other != label and body.index(other) > start
    ]
    return body[start : min(nxt) if nxt else len(body)].strip()


def test_every_slide_script_has_the_fixed_note_format():
    """Speaker, estimated time, section, script, animation cues and transition, in this order."""
    sections = _script_sections()
    assert len(sections) == 18
    for header, body in sections:
        positions = [body.find(label) for label in NOTE_LABELS]
        assert all(p >= 0 for p in positions), f"{header}: missing a note field"
        assert positions == sorted(positions), f"{header}: note fields out of order"
        assert body.startswith("Speaker: "), f"{header}: the notes start with the speaker"
        assert _field(body, "Speaker:") in SPEAKERS
        assert re.fullmatch(r"\d+:\d{2}", _field(body, "Estimated time:"))


def test_each_speaker_has_one_continuous_section_and_there_are_three_handoffs():
    """Satyam, Iesrat, Jubayer, Navjot in order; nobody returns; three handoffs."""
    order = [_field(body, "Speaker:") for _, body in _script_sections()]
    blocks = [name for i, name in enumerate(order) if i == 0 or name != order[i - 1]]
    assert blocks == list(SPEAKERS)
    handoffs = [h for h, body in _script_sections() if "Handoff:" in _field(body, "Transition:")]
    assert len(handoffs) == 3


def test_click_cues_match_the_animations_in_the_deck():
    """[CLICK] in the script, the cue list and the real clickEffect count agree on every slide."""
    with zipfile.ZipFile("docs/presentation/deck.pptx") as deck:
        pres = deck.read("ppt/presentation.xml").decode()
        rels = deck.read("ppt/_rels/presentation.xml.rels").decode()
        targets = dict(re.findall(r'Id="(rId\d+)"[^>]*Target="([^"]+)"', rels))
        targets.update({i: t for t, i in re.findall(r'Target="([^"]+)"[^>]*Id="(rId\d+)"', rels)})
        ids = re.findall(r'<p:sldId [^>]*r:id="(rId\d+)"', pres)
        real = [
            len(re.findall(r'nodeType="clickEffect"', deck.read("ppt/" + targets[i]).decode()))
            for i in ids
        ]
    sections = _script_sections()
    assert len(real) == len(sections)
    for (header, body), animations in zip(sections, real, strict=True):
        script = _field(body, "Script:")
        cues = re.findall(r"^- \[CLICK \d+\]", _field(body, "Animation cues:"), flags=re.M)
        assert script.count("[CLICK]") == len(cues) == animations, header


def test_estimated_times_follow_the_stated_formula():
    """130 words a minute plus 1.5 s per click and handoff, within one second per slide."""
    total = 0.0
    for header, body in _script_sections():
        script = _field(body, "Script:")
        spoken = re.sub(r"\[CLICK\]", "", script).replace("((", "").replace("))", "")
        handoff = 1 if "Handoff:" in _field(body, "Transition:") else 0
        seconds = len(spoken.split()) * 60 / 130 + 1.5 * (script.count("[CLICK]") + handoff)
        minutes, secs = _field(body, "Estimated time:").split(":")
        assert abs(int(minutes) * 60 + int(secs) - seconds) <= 1, header
        total += seconds
    assert 15 * 60 <= total <= 16 * 60, f"full script is {total / 60:.1f} minutes"


def test_presentation_and_report_sources_have_no_em_dashes():
    paths = [
        *Path("docs/slides").glob("*.md"),
        *Path("docs/presentation").glob("*.md"),
        *Path("docs/report").glob("*.tex"),
        Path("scripts/build_presentation.py"),
        Path("scripts/build_presentation_charts.py"),
    ]
    bad = [
        str(p)
        for p in paths
        if "\u2014" in p.read_text(encoding="utf-8")
        or "---" in p.read_text(encoding="utf-8")
        and p.suffix == ".tex"
    ]
    assert not bad, f"em dashes in {bad}"
