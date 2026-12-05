# Speaker Scripts and Rehearsal Cue Sheet

Master script for the DupHunter presentation. The speaker notes of `docs/presentation/deck.pptx` are copied from the sections below, so edit this file and rebuild the deck. Every slide has the same layout: speaker, estimated time, section, script, animation cues and transition.

**Timing.** The times are calculated, not measured. The calculation uses 130 words a minute plus 1.5 seconds for each click and each handoff. With every optional sentence the script lasts about **15:24**. With every optional sentence removed it lasts about **14:12**. The project guidelines say 15 to 20 minutes and the course outline allots 15 minutes per team, so the target is 15:00. Only a timed rehearsal can confirm the real duration, and none has been done.

**Order of speakers.** Four consecutive sections, one per person, with three handoffs. Nobody speaks twice.

| Section | Speaker | Slides | Words | Estimated time | Share |
|---|---|---|---:|---:|---:|
| 1 | Satyam Bhanot | Title, 1 to 4 | 462 | 3:47 | 24.6% |
| 2 | Iesrat Jahan | 5 to 9 | 505 | 4:05 | 26.5% |
| 3 | Md Jubayer Khan | 10 to 13 | 463 | 3:47 | 24.6% |
| 4 | Navjot Singh Shienh | 14 to 17 | 467 | 3:45 | 24.3% |
| Total | | | 1897 | 15:24 | 100% |

Markers: **[CLICK]** is one animation click. `((double parentheses))` mark an optional sentence that may be skipped (see the cut list at the end). The handoff sentence is the last sentence of a section.

## Title
Speaker: Satyam Bhanot
Estimated time: 0:31
Section: 1 of 4: Problem, data and evaluation design
Script:
Hello, we are Group 4: Satyam Bhanot, Iesrat Jahan, Navjot Singh Shienh and Md Jubayer Khan. Our project is DupHunter. It finds duplicate questions on Stack Overflow, using MinHash and locality-sensitive hashing that we wrote ourselves on Apache Spark. Our headline result is a recall of only 3.8 percent, and we will explain why it is so low. I will start with the problem and the data.
Animation cues:
- None. Do not click on this slide.
Transition:
The last sentence leads into slide 1.

## Slide 1: Problem Formulation
Speaker: Satyam Bhanot
Estimated time: 0:44
Section: 1 of 4: Problem, data and evaluation design
Script:
Stack Overflow has about 24 million questions. ((Duplicates split good answers across many pages, and moderators link them by hand.)) We study the 2.2 million Python questions. Comparing every question with every other one means 2.43 trillion pairs. [CLICK] At ten thousand comparisons a second, that would take about 7.7 years. The log-scale chart shows how fast the pairs grow. [CLICK] So DupHunter does not compare everything. LSH picks 740 million candidate pairs, which is 0.03 percent of the total. Our question is how much recall that costs. First, the data.
Animation cues:
- [CLICK 1] The bottleneck card (7.7 years at 10,000 comparisons a second) appears.
- [CLICK 2] The objective card (740 million candidates, 0.03 percent) appears.
Transition:
The last sentence leads into slide 2.

## Slide 2: Big Data Streaming ETL and Answer Key
Speaker: Satyam Bhanot
Estimated time: 0:43
Section: 1 of 4: Problem, data and evaluation design
Script:
Our data is the 68.9 gigabyte Stack Exchange archive. ((The chart shows questions per year, with a peak of 2.18 million in 2016.)) [CLICK] We never unpack it. Our ETL streams the archive out of 7z and writes Parquet tables by year in constant memory. On Super User, our development set, it parsed 1.27 million posts in 51 seconds. [CLICK] The ground truth is the duplicate links that moderators made. We point each link from the newer question to the older one, which gives 102,878 labelled Python duplicate pairs.
Animation cues:
- [CLICK 1] The ETL box appears.
- [CLICK 2] The answer-key box appears.
Transition:
The last sentence leads into slide 3.

## Slide 3: Experimental Design and Evaluation Metrics
Speaker: Satyam Bhanot
Estimated time: 0:46
Section: 1 of 4: Problem, data and evaluation design
Script:
This slide is our map. We ran nine studies in three groups: build the matcher, control cost and ranking, and test at scale. The slide numbers show where each study appears. [CLICK] Every study uses the same scorecard. Reduction alone is not enough, because an empty candidate set scores perfectly. Recall alone is not enough either, because comparing everything scores perfectly. Our main metric is recall at 10: the share of a question's known duplicates in its top ten. [CLICK] One warning. Moderators never linked many real duplicates, so precision is only a lower bound.
Animation cues:
- [CLICK 1] The scorecard heading and the first three cards appear.
- [CLICK 2] The amber precision card appears.
Transition:
Slide 4 follows directly; no pause.

## Slide 4: Distributed Similarity Architecture
Speaker: Satyam Bhanot
Estimated time: 1:03
Section: 1 of 4: Problem, data and evaluation design
Script:
Here is the pipeline. [CLICK] The first three stages turn text into shingles and then MinHash signatures. Each question is handled on its own, so hashing needs no shuffle by design. The logged run still wrote 18 gigabytes of shuffle here, and we did not trace why. [CLICK] The big shuffle comes in the last two stages. LSH groups questions by band and bucket to make candidate pairs, and then we verify them. When many questions share one bucket, the work grows with the square of its size. So hook one drops oversized buckets, and hook two can group questions before hashing. ((Our own NumPy code runs inside mapPartitions. Spark's MinHashLSH is only a baseline in E5.)) Iesrat will now show how we built and tested each part.
Animation cues:
- [CLICK 1] Stages C1 to C3 appear.
- [CLICK 2] Stages C4 and C5 and the two hooks appear.
Transition:
Handoff: Iesrat Jahan starts slide 5. Pause for one second.

## Slide 5: Shingling and Text Representation (E1)
Speaker: Iesrat Jahan
Estimated time: 0:46
Section: 2 of 4: Building and controlling the matcher
Script:
E1 asks which text we should turn into shingles. We tested 14 options on 4,000 Super User pairs, half of them duplicates. Each dot is one option. Higher means more duplicate pairs reach a Jaccard similarity of 0.2. Further left means fewer shingles per question. [CLICK] We chose title words, the red dot. 35.2 percent of duplicates reach 0.2, with only 9.6 shingles per question. Title plus body words, the orange dots, reach a little more, 39 percent. But they need seven times more shingles, and unrelated pairs overlap more too, so we would get more false candidates.
Animation cues:
- [CLICK 1] The decision card (title words, 35.2 percent) appears.
Transition:
The last sentence leads into slide 6: are the signatures accurate?

## Slide 6: MinHash Signatures from Scratch (E2)
Speaker: Iesrat Jahan
Estimated time: 0:35
Section: 2 of 4: Building and controlling the matcher
Script:
E2 checks that our MinHash signatures are accurate. Each color is a different signature length. Solid lines are measured and dashed lines are theory, and they nearly overlap. With 128 hashes, at similarity 0.51, the measured spread is 0.049 and theory says 0.044. A signature costs one kilobyte per question. ((Doubling to 256 hashes would double memory and shuffle for a small gain.)) So 128 hashes is accurate enough. Next, we turn signatures into candidate pairs.
Animation cues:
- None. Do not click on this slide.
Transition:
The last sentence leads into slide 7.

## Slide 7: LSH Banding and S-Curves (E3)
Speaker: Iesrat Jahan
Estimated time: 0:57
Section: 2 of 4: Building and controlling the matcher
Script:
LSH splits each signature into b bands of r rows. Two questions become candidates if any band matches. That gives S-shaped curves: dashed is theory, solid is measured. [CLICK] The table compares three settings. With 16 bands of 8 rows, recall at 10 is only 1 to 2 percent. With 64 bands of 2 rows, 11.4 percent of all Stack Overflow pairs become candidates, which is impossible at 2.2 million questions. [CLICK] So we chose 32 bands of 4 rows. On our two samples it keeps over 99.5 percent reduction, with recall at 10 between 8.9 and 11.5 percent. ((These are sample numbers, higher than the full run.)) The measured curves stay within one to three points of theory.
Animation cues:
- [CLICK 1] The three-row comparison table appears.
- [CLICK 2] The decision card (32 bands of 4 rows) appears.
Transition:
The last sentence leads into slide 8: what happens at full scale.

## Slide 8: Big-Bucket Skew and Pruning Policies (E7)
Speaker: Iesrat Jahan
Estimated time: 0:54
Section: 2 of 4: Building and controlling the matcher
Script:
At full scale, the data is very skewed. Keeping all 46 million buckets would emit 8.17 billion raw pairs, but 659 buckets hold about 90 percent of them. ((The biggest one alone holds 35 percent.)) Hook one, a size limit of 1,000, drops them before pairs are made. The slowest task then finishes in 148 seconds. [CLICK] We also tried dropping the most common shingles. That run was faster overall, 2,261 seconds, but its slowest task took 403 seconds, 2.7 times longer. [CLICK] It had no size limit and used different shingles, so the comparison is not fair. We also did not measure the recall cost of the size limit at full scale.
Animation cues:
- [CLICK 1] The drop-common-shingles card appears.
- [CLICK 2] The caveat card appears.
Transition:
The last sentence leads into slide 9: can tags make this cheaper?

## Slide 9: Topic Partitioning and Tag Blocking (E6)
Speaker: Iesrat Jahan
Estimated time: 0:52
Section: 2 of 4: Building and controlling the matcher
Script:
E6 asks whether grouping by tags helps. Hook two adds a tag group to the bucket key, so only questions in the same group match. ((We tried 72 groups from frequent tag sets, and the single top tag.)) Blocking cuts candidates by 60 percent. [CLICK] But runtime drops only 7.9 percent, because the bucket shuffle still dominates. [CLICK] And accuracy suffers. People choose their own tags, so the same problem often gets different tags. Blocking separates 54 percent of the true duplicate pairs, and recall at 10 falls from 3.78 to 2.71 percent. So we rejected it. Jubayer will now cover ranking, the cluster and scaling.
Animation cues:
- [CLICK 1] The runtime card (7.9 percent faster) appears.
- [CLICK 2] The decision card (rejected) appears.
Transition:
Handoff: Jubayer Khan starts slide 10. Pause for one second.

## Slide 10: Exact Verification and Re-Ranking (E4)
Speaker: Md Jubayer Khan
Estimated time: 0:54
Section: 3 of 4: Ranking, the full-scale run and scaling
Script:
E4 adds a check after LSH. First, we replace the MinHash estimate with exact Jaccard similarity. [CLICK] On 5,000 Super User questions, this changes the top candidate for 17.7 percent of the 2,780 queries that have candidates. ((The estimate runs slightly high.)) But recall at 10 stays flat at about 11.5 percent, because re-ranking can only reorder what LSH already found. [CLICK] Second, on 4,107 queries, TF-IDF over titles plus bodies lifts recall at 1 from 8.7 to 10.5 percent. In the chart, the recall at 10 bars stay flat while the recall at 1 bars rise. So bodies help with ranking, even though they added noise in E1. Next, the cluster.
Animation cues:
- [CLICK 1] The exact-Jaccard card appears.
- [CLICK 2] The TF-IDF card appears.
Transition:
The last sentence leads into slide 11.

## Slide 11: Cluster Topology and Full-Scale Core Run
Speaker: Md Jubayer Khan
Estimated time: 0:51
Section: 3 of 4: Ranking, the full-scale run and scaling
Script:
Here is our cluster. [CLICK] Two laptops with 16 gigabytes each, on wired gigabit Ethernet, running Spark 3.5.3 and Hadoop HDFS. ((Laptop A is the master and NameNode, and also runs a worker. Laptop B is a worker and DataNode.)) [CLICK] On all 2,204,200 Python questions, our chosen setting took 77 minutes. Shingling and MinHash took 18 minutes, and LSH plus evaluation took 60. The LSH phase wrote 105.6 gigabytes of shuffle, with peak task memory under one gigabyte. It pruned 99.97 percent of pairs and reached 3.78 percent recall at 10. The default 16-by-8 setting reached only 1.18 percent. Is that good against the alternatives?
Animation cues:
- [CLICK 1] The topology diagram appears.
- [CLICK 2] The four KPI tiles appear.
Transition:
The last sentence leads into slide 12.

## Slide 12: Baseline Comparison (E5)
Speaker: Md Jubayer Khan
Estimated time: 0:58
Section: 3 of 4: Ranking, the full-scale run and scaling
Script:
E5 uses Super User. The chart has a log axis for candidates. Exact search blows up fast. It needs 4.9 million pairs at 10,000 questions and 98.8 million at 50,000. At 100,000 it did not run on our laptops. [CLICK] On a shared sample of 9,650 questions, our setting reaches 11.6 percent recall at 10 with about 78,000 candidates. Exact search with a Jaccard cutoff of 0.1 reaches 35.1 percent, but needs 3.67 million candidates, 47 times more. So exact search finds more, at a much higher cost. Spark's MinHashLSH gave only 99 candidates and 2.4 percent recall. Its cutoff of 0.6 is stricter, so this is not an equal-recall comparison. These are sample numbers, not comparable with the 3.78 percent full run.
Animation cues:
- [CLICK 1] The fairness card appears.
Transition:
The last sentence leads into slide 13.

## Slide 13: Scalability Analysis (E8)
Speaker: Md Jubayer Khan
Estimated time: 1:05
Section: 3 of 4: Ranking, the full-scale run and scaling
Script:
E8 measures scaling in three panels. [CLICK] First, cores. On one laptop with 25 percent of the data, going from 1 to 8 cores gives a 3.47 times speedup. [CLICK] That is 43 percent efficiency, down from 84 percent at 2 cores. ((The median task slows as cores share the laptop, and the longest task takes 19 percent of the run.)) Second, machines. Eight cores on Laptop A took 1,932 seconds. Both laptops took 960 seconds, 2.01 times faster. [CLICK] Third, data size. Ten times more data took 6.09 times longer, while shuffle grew 10 times, from 11.6 to 115.9 gigabytes. ((The 100 percent run used speculation, and its three runs differed by 24 percent, so treat it as one measurement.)) Navjot will now explain what we did not measure.
Animation cues:
- [CLICK 1] The speedup chart (panel A) appears.
- [CLICK 2] Cards A and B appear.
- [CLICK 3] Card C appears.
Transition:
Handoff: Navjot Singh Shienh starts slide 14. Pause for one second.

## Slide 14: Limits: Operational Problems and Study Boundaries
Speaker: Navjot Singh Shienh
Estimated time: 1:01
Section: 4 of 4: Limits, error analysis, conclusions and contributions
Script:
Now the limits. First, three problems we hit on the cluster. [CLICK] One 100 percent run hung for over five hours on its last task. We never found the cause, so we stopped it and reran with speculation on. A Java update aborted our first scaling run, and a full disk lost another run's log. We repeated both. Our size limit also does not log the pairs it drops. [CLICK] Second, what we did not measure. We do not know the recall cost of the size limit at full scale. Labels are incomplete, so precision is a lower bound. E4 and E5 used Super User. And the 24 million question time, about 11 hours, is an estimate, not a measurement. Now, why is recall only 3.8 percent?
Animation cues:
- [CLICK 1] The left column (three operational problems) appears.
- [CLICK 2] The right column (three study boundaries) appears.
Transition:
The last sentence leads into slide 15.

## Slide 15: Error Analysis: Why Recall@10 Is 3.8%
Speaker: Navjot Singh Shienh
Estimated time: 1:10
Section: 4 of 4: Limits, error analysis, conclusions and contributions
Script:
Is LSH failing, or is it the data? [CLICK] Look at the pink bars. Of 102,878 labelled pairs, 71.3 percent have title similarity below 0.2. In our S-curve, a pair at 0.2 has only about a 5 percent chance of becoming a candidate. A pair at 0.38 has about 50 percent. The red line shows measured recall rising as titles overlap more. [CLICK] When titles overlap well, at 0.8 or more, 96.2 percent of pairs reach the top ten, including all 92 identical titles. So LSH works when the titles are similar. Theory predicts 9.4 percent of pairs as candidates, and we emitted 8.3. We did not isolate the reason for that 1.1 point gap. Ranking then keeps 3,697 pairs in the top ten. That is 3.6 percent per pair, and 3.78 percent as our macro metric. So most misses are duplicates that share few title words.
Animation cues:
- [CLICK 1] The funnel card appears.
- [CLICK 2] The validation card appears.
Transition:
The last sentence leads into slide 16.

## Slide 16: Conclusions and Future Work
Speaker: Navjot Singh Shienh
Estimated time: 0:49
Section: 4 of 4: Limits, error analysis, conclusions and contributions
Script:
[CLICK] To conclude. DupHunter pruned 99.97 percent of pairs across 2.2 million questions in 77 minutes on two laptops. Its behavior matched MinHash and LSH theory. We showed why the size limit is needed, why tag blocking fails, and how TF-IDF improves the top ranking. [CLICK] For future work, we would add semantic embeddings after the fast LSH filter, to reach duplicates with different wording. We would also log what the size limit drops, speed up band expansion, and run the full 24 million questions. ((Our code and a reproducible sample are on GitHub.)) Finally, here is what each of us built.
Animation cues:
- [CLICK 1] The four conclusion lines appear.
- [CLICK 2] The four future-work lines appear.
Transition:
The last sentence leads into slide 17.

## Slide 17: Individual Contributions
Speaker: Navjot Singh Shienh
Estimated time: 0:45
Section: 4 of 4: Limits, error analysis, conclusions and contributions
Script:
Satyam built the streaming ETL, the time-oriented answer key, the shared evaluation library, the error analysis, the scaling analysis and the CI checks. Iesrat implemented shingling in E1, MinHash in E2, and banded LSH in E3 with the bucket hooks. Jubayer set up the Spark and HDFS cluster, ingested the Stack Overflow data, built the E5 baselines and ran the full core run. I built verification and TF-IDF in E4, tag blocking in E6, the E7 bucket study, the Laptop B setup, the E8 runs and the report assembly. Thank you. We are happy to take questions.
Animation cues:
- None. Do not click on this slide.
Transition:
End of the talk. The appendix slides are ready for questions.

## Delivery table

| Slide | Speaker | Start | End | Words | Clicks |
|---|---|---|---|---:|---:|
| Title | Satyam Bhanot | 0:00 | 0:31 | 67 | 0 |
| 1 | Satyam Bhanot | 0:31 | 1:15 | 89 | 2 |
| 2 | Satyam Bhanot | 1:15 | 1:58 | 87 | 2 |
| 3 | Satyam Bhanot | 1:58 | 2:44 | 93 | 2 |
| 4 | Satyam Bhanot | 2:44 | 3:47 | 126 | 2 |
| 5 | Iesrat Jahan | 3:47 | 4:33 | 97 | 1 |
| 6 | Iesrat Jahan | 4:33 | 5:08 | 76 | 0 |
| 7 | Iesrat Jahan | 5:08 | 6:05 | 117 | 2 |
| 8 | Iesrat Jahan | 6:05 | 6:59 | 111 | 2 |
| 9 | Iesrat Jahan | 6:59 | 7:52 | 104 | 2 |
| 10 | Md Jubayer Khan | 7:52 | 8:46 | 110 | 2 |
| 11 | Md Jubayer Khan | 8:46 | 9:37 | 104 | 2 |
| 12 | Md Jubayer Khan | 9:37 | 10:34 | 122 | 1 |
| 13 | Md Jubayer Khan | 10:34 | 11:39 | 127 | 3 |
| 14 | Navjot Singh Shienh | 11:39 | 12:40 | 125 | 2 |
| 15 | Navjot Singh Shienh | 12:40 | 13:50 | 145 | 2 |
| 16 | Navjot Singh Shienh | 13:50 | 14:39 | 100 | 2 |
| 17 | Navjot Singh Shienh | 14:39 | 15:24 | 97 | 0 |

## Optional sentences

Cut in this order if a timed rehearsal runs over 15:00. None of these cuts removes required content, a result, or a limitation. The handoffs and the two honesty statements on slides 8 and 15 are never cut.

| Order | Slide | Optional sentence | Saves | Total after the cut |
|---:|---|---|---:|---|
| 1 | 6 | Doubling to 256 hashes would double memory and shuffle for a small gain. | 6 s | 15:18 |
| 2 | 7 | These are sample numbers, higher than the full run. | 4 s | 15:13 |
| 3 | 10 | The estimate runs slightly high. | 2 s | 15:11 |
| 4 | 13 | The 100 percent run used speculation, and its three runs differed by 24 percent, so treat it as one measurement. | 9 s | 15:02 |
| 5 | 16 | Our code and a reproducible sample are on GitHub. | 4 s | 14:58 |
| 6 | 1 | Duplicates split good answers across many pages, and moderators link them by hand. | 6 s | 14:52 |
| 7 | 2 | The chart shows questions per year, with a peak of 2.18 million in 2016. | 6 s | 14:45 |
| 8 | 8 | The biggest one alone holds 35 percent. | 3 s | 14:42 |
| 9 | 9 | We tried 72 groups from frequent tag sets, and the single top tag. | 6 s | 14:36 |
| 10 | 13 | The median task slows as cores share the laptop, and the longest task takes 19 percent of the run. | 9 s | 14:27 |
| 11 | 11 | Laptop A is the master and NameNode, and also runs a worker. Laptop B is a worker and DataNode. | 9 s | 14:18 |
| 12 | 4 | Our own NumPy code runs inside mapPartitions. Spark's MinHashLSH is only a baseline in E5. | 7 s | 14:12 |
