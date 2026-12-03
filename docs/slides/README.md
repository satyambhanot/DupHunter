# DupHunter Presentation Deck, Rehearsal Guide and Video Plan (Issue #23)

This directory holds the master slide deck, the four workstream packs and the rehearsal instructions for the
final presentation of **DupHunter**. The guideline asks for 15 to 20 minutes; a teammate reported in #23 that the
presentation is now a **pre-recorded video in which all four members speak**, with slides and video uploaded to the
D2L Dropbox by December 4. Check the announcement on D2L before recording. The deck has 18 slides (title and 17)
and is timed at 15:00.

The slides to present and upload are in **`docs/presentation/deck.pptx`**, built on the University of Calgary
"Dynamic" PowerPoint template, with the speaker script of each slide in its notes; `docs/presentation/deck.pdf` is
the same deck exported from PowerPoint. Slide numbers in this guide count from the first content slide (Problem is
slide 1); the title slide comes first and is not counted, so in the PowerPoint file every number is one higher.

---

## 1. Guideline Section 8 Mapping Matrix

All 12 required content items of Section 8 of the Course Project Guidelines map to slides and a presenter:

| # | Guideline item | Slides | Presenter |
|---|---|---|---|
| 1 | Problem and motivation | 1 | Satyam Bhanot |
| 2 | Dataset | 2, 3 | Satyam Bhanot |
| 3 | Data preprocessing | 2, 3, 6 | Satyam Bhanot, Iesrat Jahan |
| 4 | Methodology | 5, 6, 7, 8 | Iesrat Jahan |
| 5 | Algorithms | 7, 8, 10, 11 | Iesrat Jahan, Navjot Singh Shienh |
| 6 | System and implementation architecture | 5, 12 | Iesrat Jahan, Md Jubayer Khan |
| 7 | Experimental design | 4, 13 | Satyam Bhanot, Md Jubayer Khan |
| 8 | Results | 8, 9, 10, 11, 13, 14 | Iesrat Jahan, Navjot Singh Shienh, Md Jubayer Khan |
| 9 | Analysis of results | 8, 9, 10, 11, 13, 14, 16 | all |
| 10 | Challenges and limitations | 15 | Md Jubayer Khan |
| 11 | Conclusions and future work | 16 | Satyam Bhanot |
| 12 | Contributions of individual group members | 17 | all |

---

## 2. Rehearsal Timetable (target 15:00; satisfies 15 min outline and 15 to 20 min guideline)

| Presenter | Slides | Start | End | Duration |
|---|---|---|---|---|
| **Satyam Bhanot** | title, 1 to 4 | 0:00 | 3:35 | 3 min 35 s |
| **Iesrat Jahan** | 5 to 8 | 3:35 | 7:00 | 3 min 25 s |
| **Navjot Singh Shienh** | 9 to 11 | 7:00 | 9:35 | 2 min 35 s |
| **Md Jubayer Khan** | 12 to 15 | 9:35 | 13:10 | 3 min 35 s |
| **Satyam Bhanot** | 16 | 13:10 | 14:00 | 50 s |
| **All four** | 17 | 14:00 | 15:00 | 15 s each |

The times are also in the comments of `deck.md`, and `tests/test_presentation.py` checks that they run without a
gap and end between 15:00 and 20:00. Draft scripts for every slide are in `docs/presentation/speaker_scripts.md`;
each person rewrites their own in their own words.

**Rehearsal checkpoints** (the video must stay between 15:00 and 20:00, and 15:00 to 16:00 fits both the guidelines and the 15 minutes
in the course outline):
- If the total is under 15:00, speak more slowly or add a sentence from the Q&A guide below to the slides that you present.
- If it is over 16:00, cut details from slides 4, 6 and 14 first.
- If Satyam exceeds 3:50 in the first part, shorten slide 4.
- If Iesrat exceeds 3:40, move the hash equation on slide 7 to the Q&A guide.
- If Navjot exceeds 2:50, combine slides 10 and 11 into their key numbers.
- If Jubayer exceeds 3:50, shorten slide 13.

## 2a. Recording the video

1. Everyone gets the deck (`docs/presentation/deck.pptx`, with the script of each slide in its notes) by December 2.
2. Each person records their slides separately, with voice over the slides (a screen recording of the PDF is enough),
   and names the file `part_<name>.mp4`. Record in a quiet place and speak at a steady pace.
3. One person joins the parts in order, then checks the total (15:00 to 20:00) and that all four members speak.
4. Upload the slides and the video to the D2L Dropbox by December 4, and keep a copy of the confirmation. The video
   is not committed to Git.

---

## 3. Results Tracing Matrix

Every number in the deck traces to a committed result. A number whose experiment has not been run is a
`[TODO: ...]` in the slide and a `TODO` row here; `tests/test_presentation.py` checks that every `results/` path
cited without `TODO` exists.

| Slide | Stated Metric / Plot | Artifact Source |
|---|---|---|
| 1 | 24,133,975 questions; $N(N-1)/2$ for $N = 2{,}204{,}200$; 7.7 years at 10,000 comparisons/s | `results/dataset_stats.md`; arithmetic |
| 3 | Super User 13,325 duplicate questions of 516,669 (2.6%, counted from its answer key); 102,878 python pairs; questions per year | `results/dataset_stats.md`, `results/e7_buckets/bucket_comparison.csv`, `results/dataset/questions_per_year.png` |
| 4 | Metric definitions (Recall@K, MAP, NDCG, reduction ratio) | `src/evaluation/README.md` |
| 6 | E1: 14 options; AUC 0.957 best; title words 35.2% at $J \ge 0.2$, 9.6 shingles | `results/e1_representation/options.csv`, `results/e1_representation/best_options_histograms.png` |
| 7 | E2: spread 0.049 at $n=128$ (theory 0.044); 5.1 MB for 5,000 signatures | `results/e2_signature/accuracy.csv`, `results/e2_signature/cost.csv`, `results/e2_signature/accuracy.png` |
| 8 | E3: trade-off of three $(b, r)$ settings on Super User and on 9,574 Stack Overflow questions; measured vs. predicted S-curves | `results/e3_lsh_real/tradeoff.csv`, `results/e3_lsh_real/s_curves.png`, `results/e3_lsh_stackoverflow/tradeoff.csv` |
| 9 | E7 bucket profile and strategy comparison | `results/e7_buckets/bucket_profile.csv`, `results/e7_buckets/bucket_comparison.csv` |
| 10 | E6 tag blocking | `results/e6_blocking/blocking_comparison.csv` |
| 11 | E4: agreement and rank shift; Recall of the rankers | `results/e4_verification/ranking_comparison.csv`, `results/e4_verification/tfidf_comparison.csv` |
| 12 | Node roles, core-run resources, software | `results/core_pipeline_summary.md` |
| 13 | E5 exact search and shared sample | `results/e5_baselines/runs.csv`, `results/e5_baselines/shared_sample.csv` |
| 14 | E8 cores, second machine and data size (602, 1,073, 2,104, 3,664 s; 6.09 times; speculation only at 100%) | `results/e8_scaling/analysis/summary.csv`, `results/e8_scaling/analysis/README.md`, `results/e8_scaling/runs_data_scaling.csv`, `docs/e8_runbook.md` |
| 15 | Stalled run, Java update; limitations (71.3% under 0.2) | `docs/e8_runbook.md`, `results/error_analysis/README.md` |
| 16 | Full run on the python subset; scaling summary | `results/core_pipeline_summary.md`, `results/metrics.csv`, `results/e8_scaling/analysis/README.md` |
| 17 | Contributions | report Section 10 (`docs/report/`) |

---

## 4. Q&A Technical Defense Guide

Answers use only measured results; the open ones are marked. The video has no live questions, so use these for
extra detail or follow-up questions.

### Q1: Why $b=32, r=4$ and not $b=16, r=8$ or $b=64, r=2$?
- **Defense:** Labelled duplicates share few words: with title words only 35.2% reach Jaccard 0.2 and 8.9% reach 0.4 (E1). At $r=8$ (threshold 0.707) Recall@10 is 1.7%; at $r=2$ (threshold 0.125) it is 29.8%, but 3.9 million candidate pairs for 9,583 questions (reduction ratio 0.915) do not scale. $b=32, r=4$ gives Recall@10 of 11.5% with a reduction ratio of 0.998 (E3, `results/e3_lsh_real/`).

### Q2: What causes the gap between the theoretical and the measured S-curves?
- **Defense:** The mean difference is 1 to 3 points per setting, up to 10 points in single bins of 40 to 85 pairs, so part of it is sampling error. The measured rate is lower than predicted above Jaccard 0.4. One explanation is that the prediction is taken at the bin middle while the pairs lie nearer the lower end; we did not test other causes (for example the hash family).

### Q3: Why drop big buckets instead of splitting or salting them?
- **Defense:** Without a limit, 659 buckets hold 89.9% of all bucket pairs (`results/e7_buckets/bucket_profile.csv`). Splitting keeps every pair, so the total pair work does not shrink (it grows by about a third with 3 chunks, `src/verification/README.md`); what it can lower is the slowest task. We implemented and tested it but did not run it at full size, so we make no claim about its speed. The recall lost only to the limit is not measured.

### Q4: Why does the speedup level off with more cores or nodes?
- **Defense:** On one laptop the speedup is 3.47 on 8 cores. An Amdahl fit gives a serial share of 0.16 but fits roughly, so it summarises all overheads. The median task slows from 1.54 s to 2.44 s, which suggests competition for a shared resource that we did not identify, and the longest task alone is 19% of the 8-core run (`results/e8_scaling/analysis/README.md`).

### Q5: Why is Precision@K a "lower bound"?
- **Defense:** The answer key holds only duplicates that moderators linked. A candidate that is not in the key may still be a true duplicate nobody linked, so the measured precision is at most the true precision.

### Q6: Why did ten times the data take only 6.09 times as long?
- **Defense:** We measured it (`results/e8_scaling/analysis/summary.csv`): 602, 1,073, 2,104 and 3,664 s at 10%, 25%, 50% and 100%, while the shuffle data grew 10.03 times. We did not separate the cause. The 100% median is not precise: the runs used Spark speculation after a restart, and counting a discarded run of 71.2 minutes instead of its replacement would give a median of 71.2 minutes.

### Q7: What happened to the 100% run that never finished?
- **Defense:** One run stayed on its last task for hours, so we stopped it. We do not know the cause. We restarted both laptops and repeated the 100% runs (`docs/e8_runbook.md`). The full python subset had also run to completion earlier on a different core split (`results/core_pipeline_summary.md`).

---

## 5. Artifact Files in this Directory

- `deck.md`: the content of the deck (Marp-style Markdown) with the timing comments that the tests read. The PowerPoint file has the same slides and numbers; if you change a number, change it in `deck.md`, `deck.tex` and `deck.pptx`.
- `deck.tex`: an earlier Beamer version of the deck, not the file to present; build the PDF with `tectonic deck.tex` (needs the repository root as working directory for the figures: `cd` to it and run `tectonic docs/slides/deck.tex`).
- `ws1_problem_data_eval.md`, `ws2_method_algorithms.md`, `ws3_verification_challenges.md`, `ws4_architecture_conclusions.md`: the slide packs, each written by its owner.
- `docs/presentation/deck.pptx`: the deck to present, on the Dynamic template (speaker scripts in the notes).
- `docs/presentation/deck.pdf`: the same deck exported from PowerPoint (File, Save as PDF); keep it under 1 MB for the hygiene test.
- `docs/presentation/speaker_scripts.md`: draft script for every slide.
