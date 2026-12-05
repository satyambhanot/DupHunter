# Building the report

The LaTeX sources in this folder are the authoritative version of the report. Change the LaTeX first,
rebuild, and check the PDF. Never edit a compiled PDF.

| File | Purpose |
|---|---|
| `main.tex` | Preamble, section order, abstract, bibliography |
| `cover.tex` | University of Calgary cover page (course, term, instructor, group, team, date) |
| `ws*_*.tex`, `guideline_sections.tex` | Section text |
| `refs.bib` | Bibliography |
| `private_info.example.tex` | Template for the private student numbers (UCIDs) |
| `private_info.tex` | **Private, gitignored.** Your real UCIDs |

## Public build (no UCIDs)

```bash
bash scripts/build_report.sh          # writes docs/report/main.pdf; the cover lists names only
```

## Private submission build (with UCIDs)

```bash
cp docs/report/private_info.example.tex docs/report/private_info.tex   # then put the four real UCIDs in it
REPORT_PRIVATE=1 REPORT_STRICT=1 bash scripts/build_report.sh          # also writes docs/report/main_submission.pdf
```

The private build refuses to run if `private_info.tex` is missing or still has placeholder values.
`private_info.tex`, `main_submission.tex` and `main_submission.pdf` are gitignored, so they are not
committed and not part of the code ZIP (`git archive`). Upload `main_submission.pdf` to D2L; share only
`main.pdf` publicly.

## Packaging for D2L

```bash
python scripts/package_submission.py --out <folder>                # private (default): needs private_info.tex
python scripts/package_submission.py --out <folder> --mode public  # public: no UCIDs needed
```

Both modes write the report as `DupHunter_Group4_Final_Report.pdf`. Private mode picks
`docs/report/main_submission.pdf` and stops with a clear message if `private_info.tex` is missing, has a
placeholder or malformed UCID, or if the PDF lacks any of the four names or UCIDs. Public mode picks
`docs/report/main.pdf` and stops if it contains a UCID. The code ZIP is checked for private files and
UCIDs before the manifest is written, so the manifest always describes the selected report.

## Page count

The cover page is front matter (unnumbered) and is not counted. The documented rule is that the body,
without cover, references and appendices, has 10 to 15 pages; the page where the references start counts
as a body page. `scripts/check_submission.py` reports the total, the front matter, the body, the body with
the cover included, and the pages that hold only references. The report is kept at 15 or fewer pages
under both readings.
