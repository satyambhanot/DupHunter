# DupHunter Work Plan

Status on **Tuesday Dec 1, 2026**. This is the team's working plan, based on the
[revised proposal (v3)](proposal/ENSF612_Project_Proposal_v3.pdf) and the Course Project Guidelines. Every task is a
GitHub issue; issue [#26](https://github.com/satyambhanot/DupHunter/issues/26) is the short roadmap, and
[CONVENTIONS.md](CONVENTIONS.md) and [CONTRACTS.md](CONTRACTS.md) hold the rules and the interfaces between the
workstreams.

**Core idea:** one problem, studied in depth. Each stage of the duplicate search is a design choice settled by an
experiment (E1 to E8). Q1 to Q3 must be finished; SON blocking (Q4) is secondary.

## 1. Where we are

| Done and merged into `dev` | Not done |
|---|---|
| ETL, dataset profile and answer key for Super User and Stack Overflow | Report: guideline gaps and final proofreading (#24) |
| Similarity engine, verification, blocking, baselines, evaluation and scaling code, with tests | Final deck PDF, recording and its length check (#23) |
| Full python-subset core run; recorded results for E1 to E8, including E8 tests A, B and C | A teammate's README run (#22) |
| Report that builds with all four workstreams' text; error analysis | The instructor's answer on data, submission checks and upload (#25) |

## 2. Four workstreams

| Workstream | Member | Laptop | Issues still open |
|---|---|---|---|
| WS1 Data foundation and evaluation | Satyam Bhanot | lighter | #15, #22, #25, #36, #49 |
| WS2 Similarity engine | Iesrat Jahan | lighter | #23 |
| WS3 Candidate refinement and blocking | Navjot Singh Shienh | AMD Ryzen 7 5800H, cluster Laptop B | #24 |
| WS4 Cluster, baselines and scale | Md Jubayer Khan | Intel i7-13650HX, cluster Laptop A | #14, #42, #43 |

#26 (roadmap) is shared. Satyam is also assigned to every open issue to help finish them.

## 3. Experiments

| Exp. | Stage | Workstream | Issue | Status |
|---|---|---|---|---|
| E1 | Text representation (shingles) | WS2 | #27 | done on Super User |
| E2 | MinHash signature length | WS2 | #28 | done |
| E3 | LSH settings and S-curve | WS2 | #13 | done on Super User and a Stack Overflow python sample |
| E4 | Checking and ranking candidates | WS3 | #29 | done, with TF-IDF re-ranking (#40) |
| E5 | Baselines: exact search, Spark `MinHashLSH` | WS4 | #10, #11 | done; the 100,000-question exact search was not run |
| E6 | SON tag blocking (secondary) | WS3 | #16, #17 | done |
| E7 | Big LSH buckets (skew) | WS3 | #30 | done; bucket splitting (#41) closed as cut |
| E8 | Scaling: cores, machines, data size | WS1 (scripts, analysis), WS4 (runs) | #15, #32 | tests A, B and C done; the run on all of Stack Overflow was cut (#43) |

**Cut order if time runs short:** the stretch issues first (#43 data-size and full Stack Overflow run, #41 bucket
splitting, #40 TF-IDF), then SON blocking (#16, #17). A cut issue is closed as not planned with the reason.

## 4. Calendar to the hand-in

| Date | What must be true |
|---|---|
| Tue Dec 1 | Report updated; the instructor asked what data to submit |
| Wed Dec 2 | Final deck PDF; every member records their part; README run by a teammate |
| Thu Dec 3 | Final checks, `dev` merged into `main`, upload |
| **Fri Dec 4** | Report, slides, video, code and data due |

The guideline asks for a presentation of 15 to 20 minutes. A teammate reported in #23 that it is now a pre-recorded
video in which all four members speak; check the announcement before recording.

## 5. What each person does next

| Who | Next steps |
|---|---|
| **Satyam** | Report, deck, scripts and checklist updates; final checks and hand-in |
| **Everyone** | Record their own part of the presentation; check the text that describes their own work |
| **Jubayer** | Confirm their contribution paragraph (#42) |
| **One teammate** | Run the README steps for a module they did not write (#22) |

## 6. Risks

| Risk | Mitigation |
|---|---|
| A recording arrives late | Send slides and scripts on Dec 2; upload on Dec 3, not Dec 4 |
| The data to submit is still unknown | Ask the instructor now (#25) |
| The repository must be readable by the instructor and TAs | It is public; submit the link |

## 7. How we work

- Every issue has one owner and the same four-line Definition of Done. Branch `ws<N>/<issue>-short-name` from `dev`, pull
  request into `dev` with a title that starts `[#<issue>]`, `Closes #<n>` (or `Part of #<n>` when the issue stays open), the
  template filled in, the ring reviewer requested (WS1 reviews WS2, WS2 reviews WS3, WS3 reviews WS4, WS4 reviews WS1),
  CI green, squash merge. Full rules: [CONVENTIONS.md](CONVENTIONS.md) and [../CONTRIBUTING.md](../CONTRIBUTING.md).
- Never commit data. Results (small CSV files, plots, Markdown tables) go in `results/<experiment>/` with the settings
  used; every setting is in `configs/`.
- A short sync each week: what is done, what is blocked, whether we are on track for the next milestone.

## 8. Definition of done

A task is done when the pull request is merged into `dev` (CI green, one review), its results are in `results/` with the
settings used, the acceptance criteria in its issue are ticked, and anything we did not write ourselves is marked as a
library or external code.
