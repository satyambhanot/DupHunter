# Recording Guide, Traceability Matrix and Q&A Notes

Numbering: the cover is unnumbered. Content slides show "SLIDE n OF 17" in the kicker, and the PDF page is n + 1 (for example slide 3 is PDF page 4). Appendix slides are A1 to A6.

Timing: the full script lasts about 15:24 at a conservative 130 words a minute, and about 14:12 with every `((optional))` sentence removed. The guidelines say 15 to 20 minutes and the course outline allots 15 minutes per team, so the only length that satisfies both readings is 15:00. Aim for 15:00 to 15:15. The ordered cut list, with the running total after each cut, is at the end of `speaker_scripts.md`. These are calculations, not measurements: record a timed rehearsal before the final take. If the instructor confirms that 15 to 20 minutes is acceptable, the optional sentences can stay.

## Rehearsal and recording checklist
1. Open the final `.pptx` in PowerPoint and run Slide Show. Confirm the clicks per slide are 0, 2, 2, 2, 2, 1, 0, 2, 2, 2, 2, 2, 1, 3, 2, 2, 2, 0 (title, then slides 1 to 17). This was checked once automatically; check it again on the recording machine.
2. Read the notes aloud once as a group. Replace any word a speaker cannot say comfortably, but keep the numbers.
3. Rehearse with a timer. If the total is over 15:15, cut optional sentences in the order given in the cut list until you reach 15:00. If it is under 15:00, speak more slowly or put sentences back; do not add new content.
4. Practise the three handoffs: Satyam to Iesrat (end of slide 4), Iesrat to Jubayer (end of slide 9), Jubayer to Navjot (end of slide 13). Each person speaks once, in this order: Satyam (title, slides 1 to 4), Iesrat (5 to 9), Jubayer (10 to 13), Navjot (14 to 17).
5. On every graph slide, point to the axis first, then the key mark, then say what it means.
6. Record the four sections as four separate takes, one per speaker, and join them in order: Satyam, Iesrat, Jubayer, Navjot. Each take runs from the speaker's first slide to the end of their last slide, with the slides advancing as in the script. Use the same microphone level in every take, and leave about one second of silence at the start and end of each take so the joins are clean.
7. Keep the appendix PDF open for questions. Do not read slide text aloud.
8. After recording, check the video length, audio balance and that all four members speak.

## Requirement to slide and script traceability
Script sections are named "Slide n" in `speaker_scripts.md`; evidence files are in `docs/slides/README.md` section 3.

| # | Guidelines §8 item | Slides (PDF page = n + 1) | Script sections | Main evidence |
|---:|---|---|---|---|
| 1 | Problem and motivation | 1 | Title, Slide 1 | `results/dataset_stats.md` |
| 2 | Dataset | 2 | Slide 2 | `results/dataset_stats.md`, `results/dataset/superuser_etl/` |
| 3 | Data preprocessing | 2, 5 | Slides 2, 5 | `results/dataset/superuser_etl/`, `results/e1_representation/options.csv` |
| 4 | Methodology | 3 to 7 | Slides 3 to 7 | `results/e1_representation/`, `results/e2_signature/`, `results/e3_lsh_real/` |
| 5 | Algorithms | 4 to 7, 9, 10 | Slides 4 to 7, 9, 10 | `docs/CONTRACTS.md`, `results/e6_blocking/`, `results/e4_verification/` |
| 6 | System and implementation architecture | 4, 8, 11 | Slides 4, 8, 11 | `results/e7_buckets/bucket_profile.csv`, `results/core_pipeline_summary.md` |
| 7 | Experimental design | 3, 7, 12, 13 | Slides 3, 7, 12, 13 | `src/evaluation/README.md`, `results/e5_baselines/` |
| 8 | Results | 5 to 13 | Slides 5 to 13 | `results/metrics.csv` and the experiment folders |
| 9 | Analysis of results | 5 to 10, 12, 13, 15 | Slides 5 to 10, 12, 13, 15 | `results/error_analysis/README.md` |
| 10 | Challenges and limitations | 8, 12, 14, 15 | Slides 8, 12, 14, 15 | `docs/e8_runbook.md` |
| 11 | Conclusions and future work | 16 | Slide 16 | `results/metrics.csv` |
| 12 | Individual contributions | 17 | Slide 17 | `docs/slides/README.md` (team confirmation pending). Navjot reads it for all four members. |

Rubric criteria: problem and motivation (title, 1); dataset and preprocessing (2); methodology (3 to 7, 9, 10); implementation and system design (4, 8, 11, 13); results and analysis (5 to 13, 15); understanding and Q&A (14, 15, appendix); organization and quality (whole deck, slide 3 roadmap); individual contribution (17).

## Extra Q&A answers by topic
**Low recall.** *Is LSH broken?* No. 71.3% of the 102,878 labelled pairs have title Jaccard below 0.2. With b=32 and r=4, theory gives about a 5% chance of a candidate at 0.2 and about 50% at 0.38. When titles overlap at 0.8 or more, 96.2% reach the top ten. *Why is there a 1.1 point gap between theory (9.4%) and emitted candidates (8.3%)?* We did not isolate it, so we do not name a cause.

**Labels.** *Why is precision a lower bound?* Moderators never linked many real duplicates, so a correct but unlabelled candidate counts as a miss.

**Ground truth.** *How did you orient the links?* From the newer question to the older one by timestamp. On Super User, 5.8% of the stored links pointed the other way. We did not measure the same rate on Stack Overflow.

**E1.** *Why titles, when title plus body reaches 39% at J of 0.2 or more?* Titles reach 35.2% with 9.6 shingles, while title plus body needs about seven times more shingles and unrelated pairs overlap more (median 0.11 versus 0).

**Tag blocking.** *Why reject it?* It cuts candidates by 60% but runtime by only 7.9%, separates 54.4% of true pairs, and lowers recall at 10 from 3.78% to 2.71%.

**Fairness.** *Is the drop-common-shingles comparison fair?* No. That run had no size limit and used different shingles, so it is shown only with a caveat. *Is the Spark baseline fair?* Not at equal recall. It used a stricter cutoff of 0.6, and we do not compare runtimes.

**Scaling.** *What limits the speedup?* Efficiency falls from 84% to 43% at 8 cores, median task time rises, and the longest task is 19% of the run. The 100% run used speculation and its three repeats differ by 24%.

**Scope.** *What did you not measure?* The recall cost of the size limit at full scale, the full 24 million question run (the 11 hour figure is an estimate), and E4 and E5 on Stack Overflow (they used Super User).

**Dataset.** *Which dump did you use?* The Stack Exchange data dump on the Internet Archive (item `stackexchange_20260930`). The newest Super User post in our copy was created on 2026-09-30, and the archive files are dated 2026-10-06. The date we downloaded it is a team detail to confirm.

**Architecture.** *Does hashing really need no shuffle?* In the design, shingling and MinHash process each question on its own inside `mapPartitions`, so no shuffle is needed. The logged Spark run for that phase still wrote 18.1 GB of shuffle, and we did not trace why. The large shuffle (105.6 GB) is in LSH candidate generation and evaluation.
