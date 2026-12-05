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

## Page count

The cover page is front matter (unnumbered) and is not counted. The body, without references, must be
10 to 15 pages; `scripts/check_submission.py` skips a cover page when it counts.
