# Speaker Scripts & Rehearsal Cue Sheet

Spoken scripts synchronized with `docs/slides/deck.md` and embedded in the notes of `docs/presentation/deck.pptx` (the technical Q&A deck is `docs/presentation/appendix.pptx`). The notes total about 1870 words. At a natural 125 to 130 words a minute that is about 14 to 15 minutes before pauses; the schedule below allows 15:00. The course outline gives 15 minutes and the project guidelines 15 to 20, so aim for 15:00 to 16:00 and confirm with a timed recording. Each `[CLICK]` is one real animation step in the deck, so the click count of every slide matches the PowerPoint timeline.

**Speaker schedule (15:00):**
- **Satyam Bhanot:** title, slide 1, slide 2, slide 3, slide 15, and a share of slide 17 (about 15 s) = **4:25**
- **Iesrat Jahan:** slide 4, slide 5, slide 6, slide 7, and a share of slide 17 (about 15 s) = **3:20**
- **Navjot Singh Shienh:** slide 8, slide 9, slide 10, slide 16, and a share of slide 17 (about 15 s) = **3:35**
- **Md Jubayer Khan:** slide 11, slide 12, slide 13, slide 14, and a share of slide 17 (about 15 s) = **3:40**

## Title (Satyam, 0:00 to 0:35, about 70 words)
Hello, we are Group 4: Satyam Bhanot, Iesrat Jahan, Navjot Singh Shienh and Md Jubayer Khan. Our project is DupHunter. It finds duplicate questions on Stack Overflow using MinHash and locality-sensitive hashing, which we wrote ourselves on Apache Spark. We will go from the problem, through the method and the experiments, to our main result: a recall of only 3.8 percent, and what we found when we looked into why.

## Slide 1: Problem Formulation (Satyam, 0:35 to 1:15, about 80 words)
Stack Overflow holds about 24 million questions, and duplicates split useful answers across many pages. We work with the 2.2 million Python questions. Comparing every question with every other one means 2.43 trillion pairs. **[CLICK]** At ten thousand comparisons a second, that is roughly 7.7 years. The bars show how fast this grows, on a log scale. **[CLICK]** So DupHunter does not compare everything. It uses LSH to pick 740 million candidate pairs, 0.03 percent of the total, and we measure exactly what that costs in recall.

## Slide 2: Big Data Streaming ETL & Answer Key (Satyam, 1:15 to 2:05, about 100 words)
Our data is the 68.9 gigabyte Stack Exchange archive. The chart shows questions per year, peaking at 2.18 million in 2016. **[CLICK]** Instead of unpacking the archive, our ETL streams it straight out of 7z and writes Parquet tables by year, in constant memory. On the Super User development set it parsed 1.27 million posts in 51 seconds. **[CLICK]** For ground truth we use the duplicate links that moderators created. We point every pair from the newer question to the older one, which fixed the 5.8 percent stored the other way round. That leaves 102,878 labelled Python duplicate pairs.

## Slide 3: Evaluation Methodology & Metrics (Satyam, 2:05 to 2:50, about 90 words)
A pruning system needs two numbers together. Reduction ratio says how many pairs we avoided, but an empty candidate set would score perfectly. Recall says how many true duplicates survive, but comparing everything would score perfectly. Our main metric is macro Recall at 10: for each question, the share of its known duplicates that appear in the top ten. We also report MAP and NDCG for ordering. **[CLICK]** One caveat: many real duplicates were never linked by moderators, so our precision numbers are a lower bound. **[HANDOFF]** Iesrat will explain the algorithms.

## Slide 4: Distributed Similarity Architecture (Iesrat, 2:50 to 3:35, about 100 words)
Here is the pipeline, one Parquet table per stage. **[CLICK]** The first three stages turn raw text into shingles and then into MinHash signatures. They run map-only, with no shuffle: Spark reads the data and our own NumPy code runs inside mapPartitions. **[CLICK]** The last two stages build LSH candidate pairs, which needs a shuffle, and then verify them. Two hooks control the cost. Hook one drops oversized buckets, because LSH can turn quadratic when many questions share a bucket. Hook two can group questions before hashing. Spark's built-in MinHashLSH is only a baseline in experiment E5.

## Slide 5: Shingling & Text Representation (E1) (Iesrat, 3:35 to 4:25, about 100 words)
Experiment E1 asks which text to turn into shingles. We strip the HTML, keep code in its own stream, and test 14 options on 4,000 Super User pairs, half duplicates and half random. The vertical axis shows how many duplicate pairs reach Jaccard similarity 0.2, and the horizontal axis shows shingles per question. The option with the best AUC, 0.957, adds question bodies, but only 11.8 percent of duplicates reach 0.2. **[CLICK]** We chose title words. 35.2 percent reach 0.2, and each question has just 9.6 shingles. LSH needs shared words, and long bodies dilute them.

## Slide 6: MinHash Signatures from Scratch (E2) (Iesrat, 4:25 to 5:00, about 80 words)
E2 checks that our MinHash signatures are accurate. Each curve is the spread of the estimate, solid for measured and dashed for theory, and they almost overlap. We use 128 hashes. At similarity 0.51 the measured spread is 0.049 against 0.044 in theory, and a signature costs one kilobyte per question. Doubling to 256 hashes would double memory and shuffle for a small gain. So the signatures are reliable. Next: how do we turn them into candidate pairs?

## Slide 7: LSH Banding & S-Curves (E3) (Iesrat, 5:00 to 5:55, about 110 words)
LSH splits each signature into b bands of r rows. Two questions become candidates if any band matches, which gives these S-shaped curves. **[CLICK]** The table compares three settings. With 16 bands of 8 rows, recall at 10 is only 1.2 to 1.7 percent. With 64 bands of 2 rows, 11.4 percent of all Stack Overflow pairs become candidates, which is impossible at 2.2 million questions. **[CLICK]** So we locked 32 bands of 4 rows: reduction above 99.5 percent and recall at 10 of 8.9 to 11.5 percent on our two samples. Our measured curves match theory within about one to three percentage points. **[HANDOFF]** Navjot will look at what happens at full scale.

## Slide 8: Big-Bucket Skew & Pruning Policies (E7) (Navjot, 5:55 to 6:55, about 130 words)
At full scale the data is very skewed. With our setting there are 46 million buckets, and keeping them all would emit 8.17 billion raw pairs. But just 659 buckets, 0.0014 percent, hold about 90 percent of those pairs, and the single largest bucket holds 35 percent. Hook one, a size limit of 1,000, drops these before any pairs are generated, and the slowest task finishes in 148 seconds. **[CLICK]** We also tried dropping the most common shingles. That run was faster overall, 2,261 seconds, but its slowest task was 2.7 times longer, at 403 seconds. **[CLICK]** This is not a fair comparison, because that run had no size limit and used different shingles. We also did not measure how much recall the size limit alone costs at full scale.

## Slide 9: Topic Partitioning & Tag Blocking (E6) (Navjot, 6:55 to 7:45, about 100 words)
E6 asks whether blocking by tags helps. Hook two adds a tag group to each bucket key, so only questions in the same group can match. We tried 72 groups from frequent tag sets, and the single top tag. The chart shows blocking removes 60 percent of candidates. **[CLICK]** But runtime drops only 7.9 percent, because the bucket shuffle still dominates. **[CLICK]** And it hurts accuracy. Askers choose their own tags, so two phrasings of the same problem often get different tags, and blocking separates 54.4 percent of the true duplicate pairs. Recall at 10 falls from 3.78 to 2.71 percent. So we rejected blocking.

## Slide 10: Exact Verification & Re-Ranking (E4) (Navjot, 7:45 to 8:30, about 90 words)
E4 adds a verification step after LSH. First, exact Jaccard similarity instead of the MinHash estimate. **[CLICK]** On 5,000 Super User questions it changes the top-ranked candidate for 17.7 percent of queries, because the estimate runs slightly high. But recall at 10 stays flat at about 11.5 percent, since re-ranking can only reorder candidates that LSH already found. **[CLICK]** Second, TF-IDF cosine over titles plus bodies lifts recall at 1 from 8.7 to 10.5 percent. So bodies help with ranking, even though they hurt shingling in E1. **[HANDOFF]** Jubayer will show how this ran on the cluster.

## Slide 11: Cluster Topology & Full-Scale Core Run (Jubayer, 8:30 to 9:20, about 100 words)
Here is the cluster. **[CLICK]** Two 16 gigabyte laptops are connected by wired gigabit Ethernet and run Spark 3.5.3 and Hadoop 3.3.6 HDFS. Laptop A is the master and NameNode and also runs a worker. Laptop B is a worker and DataNode. **[CLICK]** On all 2,204,200 Python questions, the locked configuration took 77.3 minutes: 17.8 for shingling and MinHash, and 59.5 for LSH and evaluation. It wrote 105.6 gigabytes of shuffle, with peak task memory of 976 megabytes. It pruned 99.97 percent of pairs and reached 3.78 percent macro recall at 10. The default 16-by-8 setting reached only 1.18 percent.

## Slide 12: Baseline Comparison (E5) (Jubayer, 9:20 to 10:15, about 110 words)
Is our pruning good compared with the alternatives? E5 compares against exact search and against Spark's own MinHashLSH. Exact search blows up quickly: 4.9 million pairs at 10,000 questions, and 98.8 million at 50,000, so 100,000 was not feasible on our laptops. **[CLICK]** On a shared sample of 9,650 questions, our setting reaches 11.6 percent recall at 10 with 78,091 candidates. Exact search with a Jaccard cutoff of 0.1 reaches 35.1 percent, but needs 3.67 million candidates, 47 times more. Spark's MinHashLSH produced only 99 candidates and 2.4 percent recall, mostly because its cutoff of 0.6 is much stricter. We do not compare runtimes, because identical laptop runs varied by up to 4.6 times.

## Slide 13: Scalability Analysis: Cores, Machines & Data (E8) (Jubayer, 10:15 to 11:05, about 100 words)
E8 measures scaling in three ways. **[CLICK]** First, cores. On one laptop with 25 percent of the data, going from 1 to 8 cores gives a 3.47 times speedup. **[CLICK]** Efficiency falls from 84 to 43 percent, because tasks slow down as cores compete, and the longest straggler task takes 19 percent of the run. Second, machines: adding Laptop B on HDFS cut the 8-core runtime from 1,932 to 960 seconds, a 2.01 times speedup. **[CLICK]** Third, data size. Ten times more data took only 6.09 times longer, while shuffle grew 10.03 times, from 11.6 to 115.9 gigabytes. The 100 percent runs used speculative execution after a restart.

## Slide 14: Operational Challenges & System Limitations (Jubayer, 11:05 to 11:55, about 110 words)
Running multi-hour jobs on laptops taught us some limits. **[CLICK]** One full run hung for over five hours on its last task, and we never found the cause, so we restarted it with speculation on. An automatic Java update interrupted a run, and one run filled the disk and was replaced. Our size limit also does not log what it drops. **[CLICK]** On the method side, labels are incomplete, so precision is a lower bound. We did not isolate the recall lost to the size limit. And the 24 million question estimate of about 11 hours is an extrapolation, not a measurement. **[HANDOFF]** Satyam will explain our headline recall.

## Slide 15: Error Analysis: Why Recall@10 Is 3.8% (Satyam, 11:55 to 13:15, about 170 words)
So why is recall at 10 only 3.8 percent? Is LSH failing, or is it the data? **[CLICK]** Across all 102,878 labelled duplicate pairs, 71.3 percent have title Jaccard below 0.2. They simply share very few title words, and LSH cannot match titles that share almost nothing. The red line shows recall rising as title overlap rises, and 96.2 percent of our misses fall below the point where the S-curve reaches 50 percent. **[CLICK]** When titles do overlap well, Jaccard 0.8 or more, 96.2 percent of pairs are in the top ten, including all 92 pairs with identical titles. Theory predicts 9.4 percent of duplicate pairs as candidates, and we emitted 8.3 percent. Ranking then leaves 3,697 in the top ten, which is the 3.6 percent at pair level and 3.78 percent as our macro metric. So the low number mostly reflects how duplicates are worded, not a failure of the hashing. One caveat: about 1.1 points of the gap we could not separate into bucket limits and sampling variance. **[HANDOFF]** Navjot will conclude.

## Slide 16: Conclusions & Future Work (Navjot, 13:15 to 14:00, about 100 words)
**[CLICK]** To conclude: DupHunter pruned 99.97 percent of pairs across 2.2 million questions in 77 minutes on two laptops, and its behaviour matched MinHash and LSH theory. We showed why the size limit is needed, why tag blocking fails, and how TF-IDF improves top ranking. **[CLICK]** Next steps: add semantic embeddings after the fast LSH filter to get past the lexical ceiling, log what the size limit drops, speed up the Python band expansion, and run the full 24 million questions. Our code and a reproducible sample are on GitHub. **[HANDOFF]** Now each of us will say what we built.

## Slide 17: Individual Contributions (All four, 14:00 to 15:00, about 15 seconds each)
- **Satyam:** I built the streaming XML-to-Parquet ETL, the Super User profile and time-oriented answer key, the shared evaluation library, the 102,878-pair error analysis, the scaling analysis, and the CI submission checks.
- **Iesrat:** I implemented the HTML and code-aware shingling in E1, the universal-hash MinHash in E2, and the banded LSH in E3 with the bucket-policy and grouping hooks.
- **Navjot:** I implemented exact verification and TF-IDF re-ranking in E4, tag blocking in E6, the E7 bucket study, the Laptop B setup, the E8 and Stack Overflow E3 runs, and assembled the report.
- **Jubayer:** I set up the Spark and HDFS cluster on Laptop A, ingested the Stack Overflow data, built the E5 baselines, and ran the full 2.2 million question core run. Thank you, we are happy to take your questions.

## Delivery table (graphs to point at, click cues, transitions, rubric criteria)

| Slide | Speaker | Time | Point at | Clicks | Transition | Criteria addressed |
|---|---|---|---|---|---|---|
| Title | Satyam | 0:00 to 0:35 | Group name, topic and the one-sentence promise of the talk | none | Hands straight to the problem | Organization |
| 1 | Satyam | 0:35 to 1:15 | Log-scale bars: 2.43 trillion vs 740 million | click 1 bottleneck card, click 2 objective card | Problem becomes the pipeline's job: how was the data prepared? | Problem and motivation |
| 2 | Satyam | 1:15 to 2:05 | Yearly volume chart peak (2016); the ETL box; 102,878 pairs | click 1 ETL box, click 2 answer-key box | How will we judge any method on this data? | Dataset, preprocessing |
| 3 | Satyam | 2:05 to 2:50 | The caveat card (precision is a lower bound) | click 1 caveat card | Hand to Iesrat for the algorithms | Experimental design, metrics |
| 4 | Iesrat | 2:50 to 3:35 | Five stages C1 to C5; hooks 1 and 2 | click 1 stages C1 to C3, click 2 stages C4, C5 and hooks | What text do we hash? E1 | System design, algorithms |
| 5 | Iesrat | 3:35 to 4:25 | Red point (chosen) vs blue point (best AUC) | click 1 decision card | Are the signatures accurate? E2 | Methodology, experimental design |
| 6 | Iesrat | 4:25 to 5:00 | Solid vs dashed curves overlapping; n=128 row in the table | none | How to get candidates from signatures: E3 | Algorithms, analysis |
| 7 | Iesrat | 5:00 to 5:55 | Red (chosen) S-curve; three rows of the table | click 1 table, click 2 decision card | Hand to Navjot: what happens at full scale | Methodology, results |
| 8 | Navjot | 5:55 to 6:55 | Left bars (35% / 54.7% / 10.1%); runtime vs slowest-task bars | click 1 drop-common card, click 2 caveat card | Can tags make this cheaper? E6 | Results, challenges |
| 9 | Navjot | 6:55 to 7:45 | 60% fewer candidates vs 7.9% faster; 54.4% separated | click 1 runtime card, click 2 decision card | What can we do after LSH? E4 | Results and analysis |
| 10 | Navjot | 7:45 to 8:30 | Recall@10 bars flat, Recall@1 bars rising | click 1 exact Jaccard card, click 2 TF-IDF card | Hand to Jubayer: how it ran on the cluster | Results and analysis |
| 11 | Jubayer | 8:30 to 9:20 | Topology diagram; the four KPI tiles | click 1 topology, click 2 KPI tiles | Is that good against alternatives? E5 | System design, results |
| 12 | Jubayer | 9:20 to 10:15 | Candidate axis (log); our red marker vs exact search | click 1 fairness card | Does it scale? E8 | Results and analysis |
| 13 | Jubayer | 10:15 to 11:05 | Panel A speedup curve; panel B 1,932 to 960 s; panel C time vs shuffle | click 1 chart, click 2 cards A and B, click 3 card C | What went wrong and what we did not measure | Scalability, results |
| 14 | Jubayer | 11:05 to 11:55 | The two cards, left (operations) and right (method) | click 1 left card, click 2 right card | Hand to Satyam: why is recall 3.8%? | Challenges and limitations |
| 15 | Satyam | 11:55 to 13:15 | Pink bars (share of pairs) and the red recall line | click 1 funnel card, click 2 validation card | Hand to Navjot to conclude | Analysis of results, limitations |
| 16 | Navjot | 13:15 to 14:00 | The four conclusion lines, then the four future-work lines | click 1 conclusions, click 2 future work | Each of us states what we built | Conclusions and future work |
| 17 | All four | 14:00 to 15:00 | Own card while speaking | none | Invite questions; appendix is ready | Individual contributions |
