# Submission checklist

Section 16 of the project guidelines, with the place that satisfies each item. `python scripts/check_submission.py`
checks that every item has a location and that the report, files and links are in order; run it before the hand-in
(see issue #25). Report sections follow the numbering in the final-report issue (#24): 1 Abstract, 2 Introduction,
3 Related work, 4 Dataset, 5 Methodology, 6 Implementation, 7 Experimental design, 8 Results, 9 Analysis,
10 Conclusions, 11 Individual contributions.

| # | Item | Where it is satisfied | Status |
|---|---|---|---|
| 1 | Problem clearly defined | Report section 2; `docs/proposal/ENSF612_Project_Proposal_v3.pdf` | planned |
| 2 | Motivation and application described | Report section 2 | planned |
| 3 | Dataset identified and described | Report section 4; `results/dataset_stats.md`; `data/README.md` | planned |
| 4 | Data preprocessing explained | Report section 4; `src/etl/README.md` | planned |
| 5 | Selected algorithms explained | Report section 5; `src/similarity/README.md`, `src/blocking/README.md` | planned |
| 6 | Technical and system design details provided | Report section 6; `docs/cluster_setup.md`; `docs/CONTRACTS.md` | planned |
| 7 | Proposed approach implemented | `src/` (link to the repository in the report) | planned |
| 8 | Meaningful experiments conducted | Report section 8; `results/e1_*` to `results/e8_*`; `configs/` | planned |
| 9 | Appropriate evaluation metrics reported | Report section 7; `src/evaluation/README.md`; `results/metrics.csv` | planned |
| 10 | Relevant methods or baselines compared | Report section 8 (E5); `src/baselines/`; `results/e5_baselines/` | planned |
| 11 | Computational cost and scalability analyzed | Report section 9; `results/e8_scaling/` | planned |
| 12 | Limitations discussed | Report sections 9 and 10 | planned |
| 13 | Individual contributions reported | Report section 11 | planned |
| 14 | Appropriate references included | `docs/report/refs.bib`; the references section of the report | planned |
| 15 | Source code and run instructions included or linked | `README.md` (Reproducing the results); module READMEs | planned |
| 16 | Presentation prepared | `docs/presentation/deck.pptx`, `docs/presentation/speaker_scripts.md` | planned |
| 17 | Final report submitted in the required format | `docs/report/main_submission.pdf` (private build; `docs/report/main.pdf` is the public one; both from `docs/report/main.tex`, see `docs/report/README_BUILD.md`), 10 to 15 pages without references and appendices | planned |

Change `planned` to `done` when the place exists and has been read by someone who did not write it.

## Hand-in (due December 4)

Source of the rules: the course outline (pages 2 to 5) says that the project **report, code and data** are due on
the last day of classes, December 4, and that a team that does not submit **all three** gets a grade of zero for
every member on the project components. Slides are due at least 12 hours before the scheduled presentation time, and
a student who misses the presentation gets zero for it, so all four members must speak in the video. Files go to the
D2L Dropbox. A teammate relayed a D2L announcement (video, slides, report as one PDF, code as a zip or a GitHub link
shared with the instructor and the TA); nobody has yet posted that announcement in #124, so its details are unconfirmed.

- [ ] **Report**: final PDF with the four UCIDs (`docs/report/main_submission.pdf`, built with
      `REPORT_PRIVATE=1 bash scripts/build_report.sh` from the gitignored `private_info.tex`; packaged as
      `DupHunter_Group4_Final_Report.pdf`; the public `docs/report/main.pdf` has no UCIDs) uploaded to D2L as one PDF
- [ ] **Code**: link to https://github.com/satyambhanot/DupHunter (public, default branch `dev`) or `DupHunter_Group4_Code.zip`
      without `data/` (merging into `main` is optional repo hygiene unless requested)
- [ ] **Data (required)**: compact package `DupHunter_Group4_Data.zip` prepared per the scope in `docs/data_submission.md` (compact scope approved in writing by Professor Karami; the message is kept privately, not in the repository)
      (dataset reference/link, `scripts/download_data.sh` with release 2026-09-30 & download dates, sample IDs, 50k
      Super User processed sample + answer key + `pairs_e1`, and rebuild README; see `docs/data_submission.md`) and
      uploaded to D2L (the Stack Overflow cluster download date, 2026-11-12, is confirmed). The approval does not
      cover the dataset licence or redistribution terms, which stay unverified
- [ ] **Guides** (supplementary): `Evaluation_Guide.pdf` and `Execution_Guide.pdf`, built with `bash scripts/build_guides.sh`
      from `docs/guides/`, included in the submission folder
- [ ] **Slides** (`deck.pptx` with the student numbers added, and its PDF export from PowerPoint; the PDF is a build output and is not tracked) uploaded at least 12 hours before the presentation time
- [ ] **Video**: all four members speak, target 15:00 (15:00 satisfies both the 15 min course outline allocation and
      the 15 to 20 min guideline window); uploaded to the D2L Dropbox; it is not committed to Git (#122)
- [ ] From a clean clone, these commands build and check everything that the repository can check:

      ```bash
      pip install -r requirements.txt && pip install ruff pytest pypdf
      python -m pytest -q && ruff check . && python scripts/check_readme.py
      REPORT_PRIVATE=1 bash scripts/build_report.sh  # needs tectonic or pdflatex and docs/report/private_info.tex
      python scripts/check_submission.py           # prints "repository checks passed"
      python scripts/package_submission.py         # code zip, code link, private report copy, manifest
      python scripts/package_submission.py --guides   # the same, plus both supplementary guides built from docs/guides/ (needs tectonic or pdflatex)
      ```

      The data archive and the numbered slides are placed in `data/final_submission/` by hand
      (`docs/data_submission.md`); run `python scripts/package_submission.py --verify` afterwards.
- [ ] Confirmation screenshot of every D2L upload posted in issue #124 (hide anything private)
