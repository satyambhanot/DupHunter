# Submission checklist

Section 16 of the project guidelines, with the place that satisfies each item. `python scripts/check_submission.py`
checks that every item has a location and that the report, files and links are in order; run it before the hand-in
(see issue #25).

**Report references.** Section numbers are those printed in the final PDF (`DupHunter_Group4_Final_Report.pdf`):
the Abstract is unnumbered, then 1 Introduction, 2 Related Work, 3 Dataset and Data Preparation, 4 Method,
5 Implementation and System Design, 6 Experimental Design, 7 Results, 8 Analysis, 9 Conclusions, Limitations and
Future Work, 10 Individual Contributions, then References. "p." is the PDF page with the cover counted as page 1;
the number printed on the page is one less (PDF p. 15 is printed page 14). The same page convention is used in the
Evaluation Guide, whose Section 3 maps the guideline's twelve report items to pages and slides.

**Status words.** *Implemented* means the code, files or text exist. *Evidence checked* means the location was
compared with the compiled PDF and the repository on December 6, 2026 by the person who prepared this table. That is
not an independent read, so *cross-read by* names a teammate who did not write the item and posted that they read it
(issues #124 and #135). *Recording pending* and *submission pending* name what is still needed from the team or at
the D2L Dropbox.

| # | Item | Where it is satisfied | Status |
|---|---|---|---|
| 1 | Problem clearly defined | Report section 1, p. 2; `docs/proposal/ENSF612_Project_Proposal_v3.pdf` | Implemented; evidence checked; cross-read by Navjot Singh Shienh (#124, #135) |
| 2 | Motivation and application described | Report section 1, p. 2 | Implemented; evidence checked; cross-read by Navjot Singh Shienh (#124, #135) |
| 3 | Dataset identified and described | Report section 3, pp. 3 to 4; `results/dataset_stats.md`; `data/README.md`; `docs/data_submission.md` (licence terms unverified) | Implemented; evidence checked; cross-read by Navjot Singh Shienh (#124, #135) |
| 4 | Data preprocessing explained | Report section 3, pp. 3 to 4; `src/etl/README.md` | Implemented; evidence checked; cross-read by Navjot Singh Shienh (#124, #135) |
| 5 | Selected algorithms explained | Report section 4, pp. 4 to 6; `src/similarity/README.md`, `src/blocking/README.md` | Implemented; evidence checked; cross-read by Navjot Singh Shienh (#124, #135) |
| 6 | Technical and system design details provided | Report section 5, pp. 6 to 7; `docs/cluster_setup.md`; `docs/CONTRACTS.md` | Implemented; evidence checked; cross-read by Navjot Singh Shienh (#124, #135) |
| 7 | Proposed approach implemented | `src/`; repository link in report section 5, p. 7; full test suite and CI pass on `dev` | Implemented; tests and CI verified; cross-read by Navjot Singh Shienh (#124, #135) |
| 8 | Meaningful experiments conducted | Report section 7, pp. 8 to 11 (E1 to E8); `results/e1_*` to `results/e8_*`; `configs/` | Implemented; evidence checked; cross-read by Navjot Singh Shienh (#124, #135) |
| 9 | Appropriate evaluation metrics reported | Report section 6, p. 7 (metrics) and section 7; `src/evaluation/README.md`; `results/metrics.csv` | Implemented; evidence checked; cross-read by Navjot Singh Shienh (#124, #135) |
| 10 | Relevant methods or baselines compared | Report section 7.3, p. 10 (E5) and section 8.3, p. 13; `src/baselines/`; `results/e5_baselines/` (E5 ran on Super User) | Implemented; evidence checked; cross-read by Navjot Singh Shienh (#124, #135) |
| 11 | Computational cost and scalability analyzed | Report sections 4.4 (p. 6), 7.4 (pp. 10 to 11, E8), 8.3 (p. 13) and 8.4 (scalability, pp. 13 to 14); `results/e8_scaling/` | Implemented; evidence checked; cross-read by Navjot Singh Shienh (#124, #135) |
| 12 | Limitations discussed | Report section 8.4, pp. 13 to 14 and section 9, pp. 14 to 15; Evaluation Guide section 7 | Implemented; evidence checked; cross-read by Navjot Singh Shienh (#124, #135) |
| 13 | Individual contributions reported | Report section 10, p. 15; `docs/work_plan.md` | Implemented; wording confirmed by the team as it stands (issue #123, PR #136 removed the two open source comments); cross-read by Navjot Singh Shienh (#124, #135) |
| 14 | Appropriate references included | `docs/report/refs.bib`; References, pp. 15 to 17 | Implemented; evidence checked; cross-read by Navjot Singh Shienh (#124, #135) |
| 15 | Source code and run instructions included or linked | `README.md` (Getting started and Reproducing the results); module READMEs; `scripts/run_sample.sh`; Execution Guide; code link in report section 5, p. 7 | Implemented; compact-sample run verified; Stack Overflow rebuild and cluster path not retested; cross-read by Navjot Singh Shienh (#124, #135) |
| 16 | Presentation prepared | `docs/presentation/deck.pptx`, `docs/presentation/speaker_scripts.md`, the appendix deck | Implemented; recording pending (timed rehearsal not done, #122) |
| 17 | Final report submitted in the required format | `docs/report/main_submission.pdf` (private build; `docs/report/main.pdf` is the public one; both from `docs/report/main.tex`, see `docs/report/README_BUILD.md`): 17 PDF pages, of which 14 are body pages (limit 10 to 15, without cover and references) | Format checked by `scripts/check_submission.py`; submission pending (no D2L receipt) |

Rows 1 to 15 were read independently by Navjot Singh Shienh, who posted his row-by-row cross-read in #124 and #135.
Rows 16 and 17 also depend on the items under Hand-in below.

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
