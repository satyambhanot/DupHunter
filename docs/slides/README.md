# DupHunter Presentation Deck, Rehearsal Guide and Technical Appendix (Issue #23)

This directory holds the master slide specifications, speaker scripts, and rehearsal documentation for the final **DupHunter** presentation (**ENSF 612, Group 4**).

- **Main Presentation (`docs/presentation/deck.pptx`, exported as `deck.pdf`):** 18 slides (Title Slide + Slides 1–17), calculated at **15:24** with every optional sentence and about 14:12 without them (cut list in `speaker_scripts.md`; the target that satisfies both readings is **15:00**). The talk has four consecutive speaker sections with three handoffs, and nobody speaks twice to satisfy both the **Course Outline** (15 minutes) and **Project Guidelines §8** (15–20 minutes). Built on the University of Calgary "Dynamic" slide master with speaker scripts in each slide's notes and presentation-grade figures generated from committed `results/*.csv` tables via `scripts/build_presentation_charts.py`.
- **Technical Q&A Appendix (`docs/presentation/appendix.pptx`, exported as `appendix.pdf`):** 6 dedicated backup slides (`A1`–`A6`) kept outside the timed 18-slide main deck so Q&A defense evidence (equations, full 14-option E1 trade-off, `102,878`-pair error-analysis table, E5 fairness analysis, E8 three-runtime reconciliation, and reproducibility/data-package scope) does not crowd the 15-minute presentation or violate repository slide/file-size checks.
- **Submission Copies (`data/final_submission/`):** `DupHunter_Group4_Presentation.{pptx,pdf}` and `DupHunter_Group4_Presentation_Appendix.{pptx,pdf}` add the four team members' University of Calgary IDs on the title slide and slide 17 at build time (omitted from tracked git files to satisfy `tests/test_repo_hygiene.py`).

---

## 1. Project Guidelines §8 Coverage Matrix & Grading Rubric Alignment

All 12 required items of **Course Project Guidelines §8** (listed verbatim below) map to the 18 main slides and presenters:

| # | Official Guidelines §8 Item | Slides | Presenter(s) | Appendix Backup |
|---:|---|---|---|---|
| 1 | Problem and motivation | 1 | Satyam Bhanot | none |
| 2 | Dataset | 2 | Satyam Bhanot | A6 |
| 3 | Data preprocessing | 2, 5 | Satyam Bhanot, Iesrat Jahan | A2, A6 |
| 4 | Methodology | 3, 4, 5, 6, 7 | Satyam Bhanot, Iesrat Jahan | A1 |
| 5 | Algorithms | 4, 5, 6, 7, 9, 10 | Satyam Bhanot, Iesrat Jahan, Md Jubayer Khan | A1 |
| 6 | System and implementation architecture | 4, 8, 11 | Satyam Bhanot, Iesrat Jahan, Md Jubayer Khan | A5 |
| 7 | Experimental design | 3, 7, 12, 13 | Satyam Bhanot, Iesrat Jahan, Md Jubayer Khan | A4, A5 |
| 8 | Results | 5, 6, 7, 8, 9, 10, 11, 12, 13 | Iesrat Jahan, Md Jubayer Khan | A2, A3, A4, A5 |
| 9 | Analysis of results | 5, 6, 7, 8, 9, 10, 12, 13, 15 | Iesrat Jahan, Md Jubayer Khan, Navjot Singh Shienh | A1, A3, A4, A5 |
| 10 | Challenges and limitations | 14, 15 | Navjot Singh Shienh | A3, A5 |
| 11 | Conclusions and future work | 16 | Navjot Singh Shienh | none |
| 12 | Contributions of individual group members | 17 | Navjot Singh Shienh, for all four members | A6 |

**Presentation Grading Rubric Coverage (20% total):**
- *Problem & motivation (2%):* Title, Slide 1
- *Dataset & preprocessing (2%):* Slide 2 (+ Appendix A6)
- *Technical methodology (4%):* Slides 3, 5, 6, 7, 9, 10 (+ Appendix A1, A2)
- *Implementation & system design (3%):* Slides 4, 8, 11, 13 (+ Appendix A5)
- *Experimental results & analysis (4%):* Quantitative trade-offs across Slides 5–13 and flagship Slide 15 (+ Appendix A3, A4, A5)
- *Understanding & Q&A readiness (2%):* Explicit caveats on Slides 8, 9, 12, 13, 14, 15 + 6-slide Appendix `A1–A6`
- *Organization & presentation quality (2%):* 5-act decision-driven flow (`15:00` paced) + Slide 16 + UCalgary design system
- *Individual contribution & participation (1%):* four equal speaking sections (24% to 27% of the time each) + Slide 17

---

## 2. Rehearsal Timetable (Calculated 15:24 at 130 words a minute; Not Yet Timed)

| Section | Presenter | Assigned slides | Start | End | Duration | Share |
|---:|---|---|---:|---:|---:|---:|
| 1 | **Satyam Bhanot** | Title, slides 1 to 4 (problem, data, evaluation design, pipeline) | 0:00 | 3:47 | 3 min 47 s | 24.6% |
| 2 | **Iesrat Jahan** | Slides 5 to 9 (E1, E2, E3, E7, E6) | 3:47 | 7:52 | 4 min 5 s | 26.5% |
| 3 | **Md Jubayer Khan** | Slides 10 to 13 (E4, cluster and core run, E5, E8) | 7:52 | 11:39 | 3 min 47 s | 24.6% |
| 4 | **Navjot Singh Shienh** | Slides 14 to 17 (limits, error analysis, conclusions, contributions) | 11:39 | 15:24 | 3 min 45 s | 24.3% |

Scripts in `docs/presentation/speaker_scripts.md` hold about 1,900 spoken words. At 130 words a minute plus 1.5 s per click and handoff they last about 15:24; removing the `((optional))` sentences (ordered cut list at the end of that file) gives about 14:12. The guidelines say 15 to 20 minutes and the outline allots 15, so aim for 15:00. These are calculated times. Only a timed recording confirms the real duration. Slide 17 is read by the last speaker for all four members (the guidelines ask for the contributions to be included, and each member still presents one full section). Whether the team accepts this arrangement is for the team to confirm.

**Rehearsal & Recording Checklist (Student-Executed):**
1. Open `DupHunter_Group4_Presentation.pptx` in Microsoft PowerPoint and step through **Slide Show Mode** to verify every progressive click animation (`[CLICK]` cues on Slides 1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16; slides 6 and 17 have none) and ensure total spoken + click duration lands at about **15:00** (cut optional sentences in order if longer).
2. Keep `DupHunter_Group4_Presentation_Appendix.{pptx,pdf}` ready in a second window during live Q&A or defense.
3. Verify the recorded video plays cleanly with balanced audio across all four team members before uploading deliverables to D2L.

---

## 3. Results Tracing Matrix

Every figure and numerical claim in the main deck and appendix traces strictly to committed files under `results/` or exact documented calculations:

| Slide (Content #) | Stated Metric / Visual | Artifact Source |
|---|---|---|
| 1 (Problem) | `24,133,975` SO Q; `2,204,200` Python Q; $\binom{N}{2}=2.43 \times 10^{12}$ (theory); `740.0M` cands (`99.97%` RR); `s02_quadratic_scale.png` | `results/dataset_stats.md`, `results/metrics.csv`, arithmetic |
| 2 (Data & ETL) | `68.9 GB` raw; `516,669` SU Q (`50.9 s` ETL for `1.27M` posts); `102,878` Python dup pairs; `14,639` SU pairs (`849` swapped, `1` equal-time); `s03_questions_per_year.png` | `results/dataset_stats.md`, `results/dataset/superuser_etl/`, `results/e7_buckets/bucket_comparison.csv` |
| 3 (Experimental Design & Evaluation) | Nine-study roadmap (E1–E8 and the core run, with slide pointers); Macro `3.78%` vs. pair `3.6%` Recall@10; Reduction Ratio `99.97%`; MAP `0.0230`, NDCG@10 `0.0260`; lower-bound Precision@10 `0.41%` | `src/evaluation/README.md`, `results/error_analysis/README.md`, `results/metrics.csv` |
| 4 (Architecture) | Contract pipeline `C1–C5`; custom `mapPartitions`; `1,024 B/sig`; `70.5M` band entries; complexity bounds | `docs/CONTRACTS.md`, `results/e2_signature/cost.csv`, `results/e7_buckets/bucket_profile.csv` |
| 5 (E1 Shingling) | `14` options on `4,000` SU pairs; `word1_title` (`35.2%` $\ge 0.2$, `8.95%` $\ge 0.4$, `9.6` sh/Q, `0.896` AUC) vs. `word1_title_body_drop5` (`0.957` AUC, `11.8%` $\ge 0.2$, `30.8` sh/Q); `s06_e1_representation.png` | `results/e1_representation/options.csv` |
| 6 (E2 MinHash) | Universal hash mod $2^{31}-1$; $n=128$ SD `0.049` vs. `0.044` theory at $s=0.51$, `|bias| < 0.005`, `5.12 MB` / `0.59 s` for `5k` Q; `s07_e2_minhash.png` | `results/e2_signature/accuracy.csv`, `results/e2_signature/cost.csv` |
| 7 (E3 LSH) | SU (`9,583` Q) & SO (`9,574` Q) trade-off for `b=16/32/64`; `b=32, r=4` (`t=0.42`, `99.84%`/`99.57%` RR, `11.5%`/`8.9%` R@10, `0.9–3.1 pp` MAE); `s08_e3_scurves.png` | `results/e3_lsh_real/tradeoff.csv`, `results/e3_lsh_real/s_curve_b32_r4.csv`, `results/e3_lsh_stackoverflow/tradeoff.csv` |
| 8 (E7 Buckets) | `46,377,062` buckets, `8.17B` pairs; `659` buckets (`0.0014%`) = `89.92%` pairs; max `75,810` (`35.17%`); `size_limit(1000)` (`3,034 s`, max task `148.4 s`) vs. `drop_common(0.05)` (`2,261 s`, max task `403.5 s`); `s09_e7_buckets.png` | `results/e7_buckets/bucket_profile.csv`, `results/e7_buckets/bucket_comparison.csv` |
| 9 (E6 Blocking) | `143` SON tagsets (`72` grps); `none` (`3,127 s`, `740.0M`, `3.78%`) vs. `son` (`2,881 s`, `296.1M`, `2.71%`, `54.4%` pairs split) vs. `single_tag` (`2,412 s`, `233.5M`, `2.38%`, `62.1%` split); `s10_e6_blocking.png` | `results/e6_blocking/blocking_comparison.csv`, `results/e6_blocking/README.md` |
| 10 (E4 Verification) | `17.70%` top-1 flips (`2,780` SU queries, rank shift `0.94`); `4,107` queries: R@1 `8.9% (est) / 8.7% (exact) -> 10.0% -> 10.5% (TF-IDF)`, R@10 flat `11.5%–11.6%`; `s11_e4_reranking.png` | `results/e4_verification/ranking_comparison.csv`, `results/e4_verification/tfidf_comparison.csv` |
| 11 (Cluster & Core) | 2 laptops (i7 `8c/8GB`, Ryzen `4c/5GB`), Spark 3.5.3, HDFS 3.3.6 rep=2; `1,065 s` (`18.1 GB`) + `3,571 s` (`105.6 GB`, `976 MB` mem); `740.0M` cands, `99.97%` RR, `3.78%` R@10 vs. `1.18%` (`b=16,r=8`) | `results/core_pipeline_summary.md`, `results/metrics.csv` |
| 12 (E5 Baselines) | `10k->4.9M`, `50k->98.8M` pairs (`355 s`); `9,650` SU sample: Exact `J>=0.1` (`3.67M`, `35.1%`), Ours `b=32,r=4` (`78,091`, `11.6%`, `47×` fewer), Spark `J>=0.6` (`99`, `2.4%`); `s13_e5_baselines.png` | `results/e5_baselines/runs.csv`, `results/e5_baselines/shared_sample.csv` |
| 13 (E8 Scaling) | Test A `1/2/4/8`c: `3,632/2,153/1,245/1,046 s` (`1.00–3.47×`, `43%` eff, `s=0.16`, max task `196 s`); Test B HDFS: `1,932 / 1,154 / 960 s` (`2.01×`); Test C `10–100%`: `602–3,664 s` (`6.09×`), shuffle `11.56–115.94 GB` (`10.03×`); `s14_e8_scaling.png` | `results/e8_scaling/analysis/summary.csv`, `results/e8_scaling/analysis/stages.csv`, `results/e8_scaling/analysis/README.md` |
| 14 (Challenges/Limits) | Stalled 100% run (`app-...0009`), Java update, disk-full `71.2 min` run, `spark.speculation=true`, unisolated `size_limit` recall loss, `~11 h / ~1.3 TB` extrapolation | `docs/e8_runbook.md`, `results/error_analysis/README.md`, `results/e8_scaling/analysis/README.md` |
| 15 (Error Analysis) | `102,878` pairs: `71.3%` `<0.2`, `96.2%` misses `<0.38`, `9,702` (`9.4%`) theory vs. `8,535` (`8.3%`) obs, `3,697` top-10 (`3.6%` pair / `3.78%` macro), `96.2%` at `J>=0.8`; `s16_error_analysis.png` | `results/error_analysis/README.md`, `results/error_analysis/recall_by_similarity.csv` |
| 16–17 (Conclusions / Contribs) | Synthesized verified numbers + team workstream summary | `docs/report/`, `results/metrics.csv` |

---

## 4. Q&A Technical Defense Guide (Backed by Appendix Slides A1–A6)

Every answer relies strictly on committed results, explicitly marking unmeasured quantities:

### Q1: Why choose LSH settings $b=32, r=4$ instead of $b=16, r=8$ or $b=64, r=2$? (Appendix A1)
- **Defense:** Labelled duplicates share few title words: `35.2%` reach $J \ge 0.2$ and `8.95%` reach $J \ge 0.4$ (E1). At $r=8$ ($t \approx 0.71$), Recall@10 collapses to `1.7%` (SU) / `1.2%` (SO). At $r=2$ ($t \approx 0.13$), SO keeps `11.37%` of all pairs (`5.21M` cands on `9,574` Q), which would explode candidates at `2.2M` scale. `b=32, r=4` preserves `99.57%–99.84%` reduction while capturing `8.9%–11.5%` Recall@10 on the small samples (`results/e3_lsh_real/tradeoff.csv`, `results/e3_lsh_stackoverflow/tradeoff.csv`).

### Q2: How closely do measured S-curves match theory, and why are there small gaps? (Appendix A1)
- **Defense:** Measured S-curve probabilities differ from $1-(1-s^r)^b$ by only `0.9–3.1` percentage points on average (up to ~10 pp in sparse bins of 40–85 pairs). Measured rates slightly trail prediction above `J = 0.4` partly because theory is evaluated at bin midpoints while empirical pairs skew toward the lower edge of each bin (`results/e3_lsh_real/README.md`).

### Q3: Why is Recall@10 only `3.8%` on the 2.2M Stack Overflow run: did LSH or `size_limit(1000)` fail? (Appendix A3)
- **Defense:** Neither indicates an LSH bug, though `size_limit`-only loss was not isolated separately. S-curve theory applied to the exact title Jaccard distribution of all `102,878` pairs expects only **9,702 (9.4%)** candidates even with **no bucket limit**, because **71.3%** of duplicates have title `J < 0.2` and **96.2% of misses** sit below `s = 0.38`. LSH emitted **8,535 (8.3%)** candidates; ranking then placed `3,697` (`3.6%` pair-level / `3.78%` macro) into top-10, while reaching **96.2%** top-10 recall when `J >= 0.8` (`100%` of `92` identical-title pairs). The `~1.1 pp` candidate difference between `9.4%` theory and `8.3%` observed was not isolated, so we do not attribute it to a single cause (`results/error_analysis/README.md`). At `J = 0.2` the S-curve `1-(1-s^4)^32` gives a candidate probability of about `5%` and at `J = 0.38` about `50%`, so pairs with few shared title words are rarely proposed, but that is a probability, not an impossibility.

### Q4: Why handle big buckets by dropping `>1,000` instead of salting/splitting or pruning shingles? (Appendix A3/A5)
- **Defense:** Without a limit, `659` buckets (`0.0014%`) generate `89.92%` of all `8.17B` bucket pairs (`results/e7_buckets/bucket_profile.csv`). Splitting/salting preserves all quadratic work (growing total comparisons by ~1/3 at 3 chunks, `src/verification/README.md`) and was not benchmarked at full scale. `drop_common_shingles(0.05)` ran in `2,261 s` (`4.75%` R@10) vs. `3,034 s` (`3.78%` R@10), but ran *without* a size limit and changed the shingles, and its slowest task still spiked **2.7×** to `403.5 s` (`results/e7_buckets/bucket_comparison.csv`).

### Q5: What limits speedup across cores and nodes in E8, and why did `10×` data take `6.09×` runtime? (Appendix A5)
- **Defense:** Strong scaling reaches `3.47×` on 8 cores (`43%` efficiency; rough Amdahl fit `s = 0.16`). Three stages (`12, 15, 17`) dominate `88–92%` of runtime, median tasks slow from `1.54 s` to `2.44 s` under shared-resource contention, and the slowest task takes `196 s` (`19%` of run). For `10×` data (`10% -> 100%`), median runtime grows `6.09×` (`602 -> 3,664 s`) while shuffle grows linearly `10.03×` (`11.56 -> 115.94 GB`), noting that 100% runs enabled `spark.speculation=true` after a stalled-run restart (`results/e8_scaling/analysis/README.md`, `docs/e8_runbook.md`). Note also the runtime-boundary difference: Core `3,571 s` includes Parquet candidate writes and evaluation, whereas E6 `none` (`3,127 s`) and E7 `size_limit` (`3,034 s`) timed only `find_candidates().cache().count()`.

### Q6: Why is Precision@K called a lower bound, and why aren't Spark `MinHashLSH` runtimes directly compared in E5? (Appendix A4)
- **Defense:** Moderator duplicate links omit many true duplicates, so unlabelled duplicates retrieved by DupHunter count as misses, making measured Precision@K at most the true precision. On E5, Spark `MinHashLSH` (`2.4%` R@10, `99` cands) filtered at `J >= 0.6` whereas exact search used `J >= 0.1` (`35.1%` R@10, `3.67M` cands) and our `b=32, r=4` emitted `78,091` cands (`47×` fewer than exact, `11.6%` R@10); local runtimes varied up to `4.6×` across repeated invocations (`results/e5_baselines/README.md`).

---

## 5. Artifact Files

- `docs/presentation/recording_guide.md`: final recording checklist, numbering note, requirement traceability matrix and extra Q&A answers.
- `docs/slides/deck.md`: Master 18-slide Markdown source (`0:00–15:24` timing metadata, CI-checked keywords and `results/` citations).
- `docs/presentation/speaker_scripts.md`: Speaker notes in one fixed format (speaker, estimated time, section, script, animation cues, transition) at a calculated 130 words a minute.
- `scripts/build_presentation_charts.py`: Reproducible generator reading `results/*.csv` into `docs/presentation/assets/*.png`.
- `scripts/build_presentation.py`: Programmatic builder generating `docs/presentation/deck.pptx` (18 slides), `docs/presentation/appendix.pptx` (6 slides), and UCID-tagged submission decks under `data/final_submission/` when supplied on the CLI.
- `docs/presentation/deck.pdf` & `docs/presentation/appendix.pdf`: Microsoft PowerPoint PDF exports (`deck.pdf` at 180 DPI is kept untracked on disk like `docs/report/main.pdf` so full chart resolution is preserved while tracked `deck.pptx`, `appendix.pptx`, `appendix.pdf`, and `assets/*.png` remain under `1,000,000` bytes).
- `docs/slides/ws1_problem_data_eval.md`, `ws2_method_algorithms.md`, `ws3_verification_challenges.md`, `ws4_architecture_conclusions.md`: Original workstream packs preserved for traceability.
