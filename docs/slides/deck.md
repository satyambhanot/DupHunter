---
marp: true
theme: default
paginate: true
header: "DupHunter: Scalable Duplicate Question Detection on Apache Spark"
footer: "ENSF 612 Engineering Large-Scale Data Analytics Systems — Presentation"
---

<!-- Presenter: Satyam Bhanot | Allocated Time: 0:00 - 0:30 -->
# DupHunter: Scalable Duplicate Question Detection on Apache Spark
### Custom MinHash & Banded LSH Across 2.2 Million Stack Overflow Questions
**ENSF 612: Engineering Large-Scale Data Analytics Systems — Group 4, December 2026**

**Team Members (UCIDs included on submission build):**
- **Satyam Bhanot:** Data Foundation, Streaming ETL & Evaluation (WS1)
- **Iesrat Jahan:** Similarity Engine, Shingling, MinHash & LSH (WS2)
- **Navjot Singh Shienh:** Verification, Re-ranking & Big Buckets (WS3)
- **Md Jubayer Khan:** Cluster Infrastructure, Baselines & Scaling (WS4)

---

<!-- Presenter: Satyam Bhanot | Allocated Time: 0:30 - 1:15 -->
## 1. Problem Formulation: Exhaustive Search Across 2.2M Questions Requires 2.43 Trillion Comparisons
- **Context:** Stack Overflow holds **24,133,975** questions in this data release (`results/dataset_stats.md`); duplicate questions fragment community knowledge and waste expert effort.
- **Theoretical All-Pairs Space:** Pairwise comparison across $N = 2{,}204{,}200$ `python` questions yields:
  $$\frac{N(N-1)}{2} \approx 2.43 \times 10^{12} \text{ pairs (theoretical space; }\sim 7.7\text{ yr at }10^4\text{/s)}$$
- **Measured Pruning Objective:** Build a distributed Apache Spark LSH pipeline that avoids quadratic search — evaluating only **740.0M candidates (0.03%, 99.97% pruned)** while accepting controlled recall trade-offs.
- **Figure Citation:** `docs/presentation/assets/s02_quadratic_scale.png`, `results/dataset_stats.md`, `results/metrics.csv`

---

<!-- Presenter: Satyam Bhanot | Allocated Time: 1:15 - 2:00 -->
## 2. Big Data Streaming ETL & Answer Key: 68.9 GB Archive Ingested in Constant Memory
- **Big Data 5 Vs & Dataset Scale (`results/dataset_stats.md`):**
  - **Volume:** **68.9 GB** compressed Stack Overflow XML (`24.13M` Q, `36.10M` A); **2,204,200** `python` Q; **1.4 GB** Super User dev archive (`516,669` Q).
  - **Variety & Velocity/Skew:** Unstructured prose, HTML `<code>`/`<pre>` (`89.7%` of SO `python` Q), `PostLinks` graph (`753,625` dup links), peaked at `2.18M` Q/yr in 2016.
- **Streaming ETL (Contract C1):** Streams XML via `7z x -so` + `iterparse` in **constant memory** directly into year-partitioned Parquet (`posts_meta`, `posts_text`, `post_links`); `1.27M` Super User posts parsed in **50.9 s** (`results/dataset/superuser_etl/manifest_posts.json`).
- **Time-Oriented Answer Key (Contract C6):** `LinkTypeId = 3` pairs oriented `newer -> older` (`102,878` SO `python` pairs; `14,639` SU pairs after swapping `849` reversed and dropping `1` equal-time link).
- **Figure Citation:** `docs/presentation/assets/s03_questions_per_year.png`, `results/dataset_stats.md`

---

<!-- Presenter: Satyam Bhanot | Allocated Time: 2:00 - 2:55 -->
## 3. Experimental Design & Evaluation Metrics: Nine Studies Scored by Recall@10 and Work Saved
- **Roadmap (diagram):** three groups of studies. **I. Build the matcher:** E1 text representation (slide 5), E2 signature length (6), E3 bands and rows (7). **II. Control cost and ranking:** E7 big buckets (8), E6 tag blocking (9), E4 verification (10). **III. Prove it at scale:** core run (11), E5 baselines (12), E8 scaling (13).
- **Macro Recall@10 (primary):** per-question average $|\text{top-}10 \cap R_q| / |R_q|$, `3.78%` full run; pair-level `3.6%` counts each labelled pair once (`results/error_analysis/README.md`).
- **Reduction Ratio (RR):** $RR = 1 - |\text{candidates}| / \binom{N}{2}$, `99.97%` full run; an empty candidate set would score 100%.
- **Ranking Quality:** **MAP** `0.0230` and **NDCG@10** `0.0260` evaluate ordering within candidates.
- **Precision@10 Caveat (Lower Bound):** `0.41%`; unlinked true duplicates count as misses.
- **Unified CLI:** `src/evaluation/evaluate.py` scores Contract C4/C5 outputs identically (`results/metrics.csv`).

---

<!-- Presenter: Iesrat Jahan | Allocated Time: 2:55 - 4:00 -->
## 4. Distributed Similarity Architecture: Hashing Is Row-Wise, LSH Needs the Big Shuffle
- **Contract Data Flow:** Raw Text (C1) $\to$ Shingles (C2) $\to$ MinHash Signatures (C3) $\to$ LSH Candidates (C4) $\to$ Verified Pairs (C5). C1 to C3 process each question on its own (no shuffle by design; the logged run still wrote `18.1 GB` in this phase, cause not traced); the large shuffle (`105.6 GB`) is in LSH candidate generation and evaluation.
- **Execution Separation:** Spark DataFrames handle Parquet I/O, partitioning, and bucket shuffles; **custom NumPy code** runs inside `mapPartitions` for signatures and bucket pair enumeration (Spark `MinHashLSH` used only in E5).
- **Hooks:** Hook 1 (`size_limit`) and Hook 2 (`--groups`) attach to C4 generation; `--bands-per-pass` supports multi-pass memory reduction.
- **Cost Tiles:** `1,024 B` per signature (`2.26 GB` for `2.2M` Q), `70.5M` band entries, `105.6 GB` shuffle write (LSH + evaluation phase), `976 MB` peak task memory (full run, one pass).
- **Complexity Bounds:** MinHash is linear in questions; unbounded LSH grows with $N^2$ under bucket skew, while `size_limit(L)` bounds emitted pairs.
- **Figure Citation:** `docs/CONTRACTS.md`, `results/e2_signature/cost.csv`, `results/e7_buckets/bucket_profile.csv`

---

<!-- Presenter: Iesrat Jahan | Allocated Time: 4:00 - 4:45 -->
## 5. Shingling & Text Representation (E1): Title Word 1-Grams Triple High-Overlap Duplicates
- **HTML & Code Isolation:** Strips HTML markup and separates `<code>`/`<pre>` blocks into a distinct stream before tokenizing on letters, digits, and `_`.
- **14 Representations Benchmarked (`4,000` SU pairs = `2,000` dup + `2,000` rand, `results/e1_representation/options.csv`):**
  - `word1_title_body_drop5` achieved highest AUC (**0.957**, `30.8` shingles/Q), but only **11.8%** of duplicates reached $J \ge 0.2$ and **2.5%** reached $J \ge 0.4$.
  - **`word1_title` (Chosen):** **35.2%** reach $J \ge 0.2$ (**8.95%** reach $J \ge 0.4$, highest of all 14), **0.000** random-pair median, **0.896** AUC, and only **9.6 shingles/Q**.
- **Design Trade-Off:** LSH needs duplicates to cross the S-curve threshold, not merely rank slightly above zero — at the cost of low lexical overlap on some duplicate titles.
- **Figure Citation:** `docs/presentation/assets/s06_e1_representation.png`, `results/e1_representation/options.csv`

---

<!-- Presenter: Iesrat Jahan | Allocated Time: 4:45 - 5:20 -->
## 6. MinHash Signatures from Scratch (E2): 128 Universal Hashes Match Theory at 1 KB/Q
- **Universal Modular Hashing:** $h_i(x) = (a_i x + b_i) \bmod (2^{31}-1)$, $P(h_i(A)=h_i(B)) = J(A,B)$.
- **Empirical Verification (`results/e2_signature/accuracy.csv`, `cost.csv`):**
  - Tested $n \in \{32, 64, 128, 256\}$; empirical SD tracks $\sigma = \sqrt{s(1-s)/n}$ closely across $s \in [0.1, 0.9]$.
  - At **$n = 128$ (Chosen):** measured SD = **0.049** vs. theory **0.044** at $s = 0.51$, $|\text{bias}| < 0.005$ across all exact-similarity bins, **1,024 B/Q** (`5.12 MB` and `0.59 s` per 5k Q on 1 core).
- **Prefix Stability:** Independent seeded RNG ensures shorter signatures are strict prefixes of longer ones for clean ablations.
- **Figure Citation:** `docs/presentation/assets/s07_e2_minhash.png`, `results/e2_signature/accuracy.csv`

---

<!-- Presenter: Iesrat Jahan | Allocated Time: 5:20 - 6:25 -->
## 7. LSH Banding & S-Curves (E3): `b=32, r=4` Tracks Theory Within 1–3 Points Across Both Sites
- **Banded Candidate Probability:** $P(\text{cand}) = 1 - (1 - s^r)^b$ with inflection threshold $t \approx (1/b)^{1/r}$.
- **Cross-Site Empirical Results (`results/e3_lsh_real/tradeoff.csv`, `results/e3_lsh_stackoverflow/tradeoff.csv`):**
  - `b=16, r=8` ($t=0.71$): SU `1.7%` R@10 (`153` cands); SO `1.2%` R@10 (`368` cands) — starves recall.
  - **`b=32, r=4` ($t=0.42$, Chosen):** SU **11.5%** R@10 (**99.84%** RR, `73,889` cands); SO **8.9%** R@10 (**99.57%** RR, `198,270` cands).
  - `b=64, r=2` ($t=0.13$): SU `29.8%` R@10 (`91.5%` RR); SO `18.9%` R@10 (`88.6%` RR — keeps `11.4%` of all pairs, infeasible at 2.2M).
- **Theory vs. Reality:** Measured S-curves match theory with **0.9–3.1 pp** mean absolute error across both datasets.
- **Figure Citation:** `docs/presentation/assets/s08_e3_scurves.png`, `results/e3_lsh_real/tradeoff.csv`

---

<!-- Presenter: Navjot Singh Shienh | Allocated Time: 6:25 - 7:25 -->
## 8. Big-Bucket Skew & Pruning Policies (E7): 659 Buckets Hold 89.9% of All 8.17B Pairs
- **Severe Power-Law Skew (`results/e7_buckets/bucket_profile.csv`):** Without limits, `46,377,062` buckets (`70.53M` entries) generate `8,169,806,898` candidate pairs; **659 buckets (`0.0014%`) > 1,000 members hold 89.92%** (`7.35B` pairs), and the single largest bucket (`75,810` Q) holds **35.17%**.
- **Hook 1 (`size_limit(1000)`):** Pre-counts bucket sizes in one shuffle and drops buckets `> 1,000` before pair materialization (`3,034 s`, slowest task **148.4 s**, `740.0M` cands, `3.78%` R@10).
- **vs. `drop_common_shingles(0.05)` (`results/e7_buckets/bucket_comparison.csv`):** `2,261 s`, `578.1M` cands, `4.75%` R@10 — **but slowest task spiked 2.7× to 403.5 s**.
- **Methodological Caveat:** `drop_common_shingles` ran *without* a size limit and changed the underlying shingles, so the two runs are **not like-for-like**; recall lost *only* to `size_limit(1000)` was not isolated.
- **Figure Citation:** `docs/presentation/assets/s09_e7_buckets.png`, `results/e7_buckets/bucket_profile.csv`

---

<!-- Presenter: Navjot Singh Shienh | Allocated Time: 7:25 - 8:15 -->
## 9. Topic Partitioning & Tag Blocking (E6): SON Cuts 60% of Candidates but Separates 54% of True Duplicates
- **Hook 2 (`--groups`):** Prefixes bucket keys with a frequent-tag group ID so cross-group pairs never collide (`143` SON tagsets, `72` groups, SON `64.68 s` vs. FPGrowth `9.88 s`).
- **Empirical Failure Analysis (`results/e6_blocking/blocking_comparison.csv`):**
  - `none` (baseline): `3,127 s`, `740.0M` cands, **3.78%** R@10 (`0.0230` MAP).
  - `son` groups: `2,881 s` (**-7.9%** time), `296.1M` cands (**-60.0%**), **2.71%** R@10, **54.4% labelled pairs split**.
  - `single_tag`: `2,412 s` (`-22.9%` time), `233.5M` cands (`-68.4%`), **2.38%** R@10, **62.1% labelled pairs split**.
- **Engineering Decision:** **Rejected** for the core pipeline — shuffle and skew costs limit runtime savings while user-tag variation breaks half of true duplicates.
- **Figure Citation:** `docs/presentation/assets/s10_e6_blocking.png`, `results/e6_blocking/blocking_comparison.csv`

---

<!-- Presenter: Navjot Singh Shienh | Allocated Time: 8:15 - 9:05 -->
## 10. Exact Verification & Candidate Re-Ranking (E4): Exact Jaccard Flips 17.7% Top-1; TF-IDF Lifts R@1 to 10.5%
- **Refinement Stage (Contract C4 $\to$ C5):** Evaluates true shingle Jaccard $J_{\text{exact}}(A,B)$ and optional TF-IDF cosine similarity only on emitted LSH candidates.
- **Verification Accuracy (`5,000` SU Q, `2,780` queries, `13,417` pairs, `results/e4_verification/ranking_comparison.csv`):**
  - MinHash overstates slightly (mean est `0.2654` vs. exact `0.2507`), flipping the top-1 pick on **17.70%** of queries (`82.30%` agreement, mean rank shift `0.94`).
- **Re-Ranking Lift (`4,107` SU queries, `results/e4_verification/tfidf_comparison.csv`):**
  - **Recall@1** rises from `8.9%` (MinHash est) and `8.7%` (Exact Jaccard) $\to$ `10.0%` (TF-IDF titles) $\to$ **10.5%** (TF-IDF title+body); **MAP** rises `0.0986 -> 0.1094`.
  - **Recall@10 stays flat (`11.5%–11.6%`):** re-ranking cannot recover duplicates omitted by LSH, while body context helps once LSH has narrowed the pool.
- **Figure Citation:** `docs/presentation/assets/s11_e4_reranking.png`, `results/e4_verification/tfidf_comparison.csv`

---

<!-- Presenter: Md Jubayer Khan | Allocated Time: 9:05 - 9:55 -->
## 11. Cluster Topology & Full-Scale Core Run: 99.97% Pair Reduction Across 2.2M Questions in 77 Min
- **Physical Testbed (`results/core_pipeline_summary.md`):** Two 16 GB consumer laptops connected via wired 1 Gbps Ethernet, Apache Spark 3.5.3 standalone, Hadoop 3.3.6 HDFS (rep=2), Java 17:
  - **Laptop A (i7-13650HX):** Master + NameNode + Worker/DataNode (`8 cores, 8 GB` worker, `4 GB/exec`).
  - **Laptop B (Ryzen 7 5800H):** Worker + DataNode (`4 cores, 5 GB` core run; `8 cores` in scaling).
- **Full 2,204,200-Question Measured Results (`results/metrics.csv`):**
  - Stage 1 (Shingles + MinHash `n=128`): **1,065 s** (`17.8 min`), `18.1 GB` shuffle write.
  - Stage 2 (LSH `b=32, r=4` + Eval): **3,571 s** (`59.5 min`), `105.6 GB` shuffle write, **976 MB** peak task memory.
  - Accuracy & Pruning: **740,022,352** candidates, **99.97% RR**, **3.78% macro Recall@10** (`0.0230` MAP, `0.0260` NDCG@10) — **3.2×** the `1.18%` R@10 of default `b=16, r=8`.
- **Figure Citation:** `results/core_pipeline_summary.md`, `results/metrics.csv`

---

<!-- Presenter: Md Jubayer Khan | Allocated Time: 9:55 - 10:55 -->
## 12. Baseline Comparison (E5): 47× Fewer Candidates Than Exact Search Without MLlib's Cutoff Trap
- **Exact All-Pairs Scaling (`results/e5_baselines/runs.csv`):** Grows from `4.9M` pairs (`10k` Q) to `98.8M` pairs (`50k` Q, `355 s` best engine); `100k` infeasible locally.
- **Shared `9,650` Super User Sample (`results/e5_baselines/shared_sample.csv`):**
  - Exact (`J >= 0.1`): `3,671,388` candidates, **35.1%** R@10 (`68.5%` labelled pairs pass threshold).
  - **`Ours b=32, r=4` (Chosen):** `78,091` candidates (**47× fewer**), **11.6%** R@10.
  - `Ours b=64, r=2`: `3,660,207` candidates, `33.8%` R@10; `Spark MinHashLSH` (5 tables, `J >= 0.6`): `99` candidates, `2.4%` R@10.
- **Fairness Caveats:** Spark MLlib's `2.4%` recall is dominated by its `J >= 0.6` cutoff, not algorithmic inferiority; runtimes omitted because identical laptop runs varied up to **4.6×**.
- **Figure Citation:** `docs/presentation/assets/s13_e5_baselines.png`, `results/e5_baselines/shared_sample.csv`

---

<!-- Presenter: Md Jubayer Khan | Allocated Time: 10:55 - 11:55 -->
## 13. Scalability Analysis (E8): 3.47× on 8 Cores, 2.01× on 2 Laptops, 6.09× Time for 10× Data
- **Test A — Strong Scaling (25% SO, Laptop B local, medians of 3 runs):** Speedup **1.00× / 1.69× / 2.92× / 3.47×** (`1/2/4/8` cores); efficiency falls `100% -> 43%` (Amdahl rough fit `s=0.16`, `88–92%` in stages `12/15/17`, median task slows `1.54 -> 2.44 s`, longest task `196 s` = `19%`, shuffle constant `28.0 GB`).
- **Test B — Multi-Node HDFS (25% SO):** `Laptop A (8c): 1,932 s` $\to$ `A+B (4+4c): 1,154 s` $\to$ `A+B (8+8c): 960 s` (**2.01×** over A:8, **1.20×** over 4+4; `B:8` local excluded from HDFS comparison).
- **Test C — Data Scaling (A+B 8+8c HDFS):** `10% / 25% / 50% / 100%` take **602 / 1,073 / 2,104 / 3,664 s** (**6.09×** time for **10×** data); shuffle scales linearly **11.56 $\to$ 115.94 GB** (**10.03×**); peak mem `269 -> 965 MB`.
- **Caveat:** Only 100% Test C runs enabled `spark.speculation=true` after restarting from a stalled run.
- **Figure Citation:** `docs/presentation/assets/s14_e8_scaling.png`, `results/e8_scaling/analysis/summary.csv`

---

<!-- Presenter: Md Jubayer Khan | Allocated Time: 11:55 - 12:55 -->
## 14. Limits: Three Operational Problems and Three Study Boundaries
- **Operational problems (`docs/e8_runbook.md`):**
  - *Hung run:* One 100% run hung 5+ hours on its final task (cause not found); stopped and rerun with `spark.speculation=true`; the three 100% runs differ by 24%.
  - *Java update and full disk:* An automatic Java update aborted the first scaling run (all Test A runs redone); a full disk lost one run's event log (run replaced).
  - *Silent drops:* `size_limit(1000)` does not log the pairs it removes.
- **Study boundaries (what we did not measure):**
  - Recall cost of `size_limit(1000)` at `2.2M` scale; incomplete moderator labels make Precision@10 a lower bound.
  - E4 and E5 used Super User; the full `24.1M` SO time (`~11 h`) is an estimate, not a measurement.

---

<!-- Presenter: Satyam Bhanot | Allocated Time: 12:55 - 14:10 -->
## 15. Error Analysis: Why Headline Recall@10 Is 3.8% — Lexical Title Ceiling & Funnel Diagnosis
- **Complete `102,878`-Pair Diagnostic (`results/error_analysis/README.md`, `recall_by_similarity.csv`):**
  - **71.3%** of labelled duplicates share exact title Jaccard $J < 0.2$; **96.2%** of top-10 misses fall below $s = 0.38$ (50% LSH threshold).
  - Theoretical S-curve predicts **9,702 (9.4%)** candidates; LSH actually emits **8,535 (8.3%)**.
  - Candidate ranking filters `8,535 -> 6,516` (top-100) $\to$ **3,697 (3.6% pair-level / 3.78% macro)** in top-10.
- **LSH Works Where Titles Overlap:** At $J \ge 0.8$, **96.2%** reach top-10 (**100%** of all `92` pairs with identical title shingles).
- **Honesty Caveat:** Low title overlap is the dominant factor observed, while the `~1.1 pp` candidate gap (`9.4% vs. 8.3%`) was not isolated, so we name no single cause.
- **Figure Citation:** `docs/presentation/assets/s16_error_analysis.png`, `results/error_analysis/recall_by_similarity.csv`

---

<!-- Presenter: Navjot Singh Shienh | Allocated Time: 14:10 - 15:00 -->
## 16. Conclusions & Future Work: Validated Sub-Quadratic Engine Ready for Semantic Recall
- **Verified Engineering Conclusions:**
  1. **Scale & Pruning:** Pruned **99.97%** of pairs across `2.20M` Python questions in `77.3 min` (`105.6 GB` LSH shuffle, `976 MB` peak task mem).
  2. **Theory Confirmed:** MinHash SD (`0.049` vs. `0.044`), LSH S-curves (`1–3 pp` MAE), and candidate yield (`8.3%` vs. `9.4%`) match theory closely.
  3. **Empirical Discipline:** Demonstrated why `size_limit` is essential (`659` buckets = `89.9%` pairs), why SON blocking fails (`54.4%` pairs split), and how TF-IDF boosts R@1 (`+1.8 pp` over exact Jaccard).
- **Future Work:**
  1. **Hybrid Semantic Recall:** Pair LSH with dense embeddings or body/code-hybrid ANN to overcome the `71.3%` low-title-overlap ceiling.
  2. **Instrumented Bucket Accounting:** Log dropped bucket pairs to isolate `size_limit` recall loss directly.
  3. **Native LSH Acceleration & Full SO Scale-Out:** Move band expansion to native JVM/Cython to cut straggler tail latency (`196 s`) and test full `24.1M` SO (`~11 h`, `~1.3 TB` extrapolated shuffle).
- **Code & Reproducibility:** <https://github.com/satyambhanot/DupHunter> (`README.md`, compact `50k` Super User sample package)

---

<!-- Presenter: All Members | Allocated Time: 15:00 - 16:00 -->
## 17. Individual Contributions
- **Satyam Bhanot (WS1):** Streaming XML-to-Parquet ETL, Super User dataset profile and time-oriented answer key, unified evaluation library and `102,878`-pair error analysis, E8 scaling scripts and analysis, CI and submission checks.
- **Iesrat Jahan (WS2):** Custom HTML/code-aware shingling (E1), modular universal-hash MinHash with prefix stability (E2), and banded LSH engine (E3) with bucket-policy and grouping hooks.
- **Navjot Singh Shienh (WS3):** Exact Jaccard and TF-IDF verification/re-ranking (E4), SON and single-tag blocking (E6), big-bucket skew study (E7), Laptop B cluster setup, E8 and Stack Overflow E3 runs, final report assembly.
- **Md Jubayer Khan (WS4):** Spark Master/HDFS cluster on Laptop A, Stack Overflow ingestion and dataset profile, exact-search and Spark `MinHashLSH` baselines (E5), and full `2.2M` core pipeline execution.
