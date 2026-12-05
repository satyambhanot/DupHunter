# Speaker Scripts & Rehearsal Cue Sheet

Spoken scripts synchronized with `docs/slides/deck.md` and embedded in the notes of `docs/presentation/deck.pptx` (the technical Q&A deck is `docs/presentation/appendix.pptx`). The notes total about 1950 words. At a conservative 130 words a minute, plus 1.5 seconds for each click and each handoff, the full script lasts about 16:00; with every optional sentence (marked `((like this))`) removed it lasts about 14:48. The project guidelines say 15 to 20 minutes and the course outline allots 15 minutes per team, so the only length that satisfies both readings is 15:00. Aim for 15:00 to 15:15 and use the optional-cuts table at the end of this file to get there. Faster speakers keep more optional sentences, slower speakers drop more. Only a timed recording can confirm the real duration. Each `[CLICK]` is one real animation step in the deck, so the click count of every slide matches the PowerPoint timeline.

**Speaker schedule (16:00 with every optional sentence):**
- **Satyam Bhanot:** title, slide 1, slide 2, slide 3, slide 15, and a share of slide 17 (about 15 s) = **4:25**
- **Iesrat Jahan:** slide 4, slide 5, slide 6, slide 7, and a share of slide 17 (about 15 s) = **3:45**
- **Navjot Singh Shienh:** slide 8, slide 9, slide 10, slide 16, and a share of slide 17 (about 15 s) = **3:45**
- **Md Jubayer Khan:** slide 11, slide 12, slide 13, slide 14, and a share of slide 17 (about 15 s) = **4:05**

## Title (Satyam, 0:00 to 0:30, about 70 words)
Hello, we are Group 4: Satyam Bhanot, Iesrat Jahan, Navjot Singh Shienh and Md Jubayer Khan. Our project is DupHunter. It finds duplicate questions on Stack Overflow, using MinHash and locality-sensitive hashing that we wrote ourselves on Apache Spark. Our main result is a recall of only 3.8 percent. We will show the method and the experiments, and then explain why the number is so low.

## Slide 1: Problem Formulation (Satyam, 0:30 to 1:15, about 90 words)
Stack Overflow has about 24 million questions. ((Duplicates split good answers across many pages, and moderators link them by hand.)) We study the 2.2 million Python questions. Comparing every question with every other one means 2.43 trillion pairs. **[CLICK]** At ten thousand comparisons a second, that would take about 7.7 years. The log-scale chart shows how fast the pairs grow. **[CLICK]** So DupHunter does not compare everything. LSH picks 740 million candidate pairs, which is 0.03 percent of the total. Our question is how much recall that costs.

## Slide 2: Big Data Streaming ETL & Answer Key (Satyam, 1:15 to 2:00, about 90 words)
Our data is the 68.9 gigabyte Stack Exchange archive. ((This chart shows questions per year, with a peak of 2.18 million in 2016.)) **[CLICK]** We do not unpack the archive. Our ETL streams it out of 7z and writes Parquet tables by year, using constant memory. On the Super User development set, it parsed 1.27 million posts in 51 seconds. **[CLICK]** The ground truth comes from duplicate links made by moderators. We point each link from the newer question to the older one. On Stack Overflow, this gives 102,878 labelled Python duplicate pairs.

## Slide 3: Experimental Design & Evaluation Metrics (Satyam, 2:00 to 2:55, about 110 words)
This slide is our map. We ran nine studies in three groups. First, we build the matcher: the text, the signature length and the bands. Second, we control cost and ranking. Third, we test it at scale. The slide numbers show where each study appears. **[CLICK]** Every study uses the same scorecard. Reduction alone is trivial, because an empty candidate set scores perfectly. Recall alone is trivial too, because comparing everything scores perfectly. Our main metric is Recall at 10: the share of a question's known duplicates that appear in its top ten. **[CLICK]** One warning. Moderators never linked many real duplicates, so our precision is only a lower bound. **[HANDOFF]** Iesrat will now explain the algorithms.

## Slide 4: Distributed Similarity Architecture (Iesrat, 2:55 to 4:00, about 130 words)
This is our pipeline. Each stage writes its own Parquet table. **[CLICK]** The first three stages turn text into shingles and then into MinHash signatures. Each question is handled on its own, so the hashing itself needs no shuffle. Spark reads the data, and our NumPy code runs inside mapPartitions. The logged run still wrote 18 gigabytes of shuffle in this phase, and we did not trace why. **[CLICK]** The big shuffle comes in the last two stages. LSH groups questions by band and bucket to build candidate pairs, and then we verify them. If many questions share one bucket, the work grows with the square of its size. So hook one drops oversized buckets, and hook two can group questions before hashing. Spark's own MinHashLSH is only a baseline in E5.

## Slide 5: Shingling & Text Representation (E1) (Iesrat, 4:00 to 4:45, about 100 words)
E1 asks which text we should turn into shingles. We tested 14 options on 4,000 Super User pairs, half duplicates and half random. Each dot is one option. Higher means more duplicate pairs reach a Jaccard similarity of 0.2. Further left means fewer shingles per question. **[CLICK]** We chose title words, the red dot. 35.2 percent of duplicates reach 0.2, with only 9.6 shingles per question. Title plus body words, the orange dots, reaches a little more, 39 percent. But it needs seven times more shingles, and unrelated pairs overlap more too, so we would get more false candidates.

## Slide 6: MinHash Signatures from Scratch (E2) (Iesrat, 4:45 to 5:20, about 80 words)
E2 checks that our MinHash signatures are accurate. Each color is a different signature length. Solid lines are measured, dashed lines are theory, and they nearly overlap. With 128 hashes, at similarity 0.51, the measured spread is 0.049 and theory says 0.044. A signature costs one kilobyte per question. ((Doubling to 256 hashes would double memory and shuffle for a small gain.)) So 128 hashes is accurate enough. Next, we turn signatures into candidate pairs.

## Slide 7: LSH Banding & S-Curves (E3) (Iesrat, 5:20 to 6:25, about 130 words)
LSH splits each signature into b bands of r rows. Two questions become candidates if any band matches. That gives these S-shaped curves, dashed for theory and solid for measured. **[CLICK]** The table compares three settings. With 16 bands of 8 rows, recall at 10 is only 1 to 2 percent. With 64 bands of 2 rows, 11.4 percent of all Stack Overflow pairs would become candidates. That is impossible at 2.2 million questions. **[CLICK]** So we chose 32 bands of 4 rows. On our two samples it keeps over 99.5 percent reduction, with recall at 10 between 8.9 and 11.5 percent. ((Those are sample numbers, so they are higher than the full run.)) The measured curves stay within one to three points of theory. **[HANDOFF]** Navjot will show what happens at full scale.

## Slide 8: Big-Bucket Skew & Pruning Policies (E7) (Navjot, 6:25 to 7:25, about 120 words)
At full scale, the data is very skewed. Our setting creates 46 million buckets, and keeping them all would emit 8.17 billion raw pairs. But 659 buckets hold about 90 percent of those pairs. ((The biggest bucket alone holds 35 percent.)) Hook one, a size limit of 1,000, drops these buckets before pairs are made. The slowest task then finishes in 148 seconds. **[CLICK]** We also tried dropping the most common shingles. That run was faster overall, 2,261 seconds. But its slowest task took 403 seconds, 2.7 times longer. **[CLICK]** That run had no size limit and used different shingles, so it is not a fair comparison. And we did not measure how much recall the size limit costs at full scale.

## Slide 9: Topic Partitioning & Tag Blocking (E6) (Navjot, 7:25 to 8:15, about 100 words)
E6 asks whether grouping by tags helps. Hook two adds a tag group to the bucket key, so only questions in the same group can match. ((We tried 72 groups built from frequent tag sets, and the single top tag.)) In the chart, blocking cuts candidates by 60 percent. **[CLICK]** But runtime drops only 7.9 percent, because the bucket shuffle still dominates. **[CLICK]** And accuracy suffers. People choose their own tags, so two wordings of the same problem often get different tags. Blocking separates 54 percent of the true duplicate pairs, and recall at 10 falls from 3.78 to 2.71 percent. So we rejected it.

## Slide 10: Exact Verification & Re-Ranking (E4) (Navjot, 8:15 to 9:05, about 100 words)
E4 adds a check after LSH. First, we replace the MinHash estimate with exact Jaccard similarity. **[CLICK]** On 5,000 Super User questions, this changes the top candidate for 17.7 percent of the 2,780 queries that have candidates. ((The estimate runs slightly high.)) But recall at 10 stays flat at about 11.5 percent, because re-ranking can only reorder what LSH already found. **[CLICK]** Second, on 4,107 queries, TF-IDF over titles plus bodies lifts recall at 1 from 8.7 to 10.5 percent. So bodies help with ranking, even though they added noise in E1. **[HANDOFF]** Jubayer will now show how this ran on the cluster.

## Slide 11: Cluster Topology & Full-Scale Core Run (Jubayer, 9:05 to 9:55, about 100 words)
Here is our cluster. **[CLICK]** Two laptops with 16 gigabytes of memory each, joined by wired gigabit Ethernet. They run Spark 3.5.3 and Hadoop HDFS. ((Laptop A is the master and NameNode, and also runs a worker. Laptop B is a worker and DataNode.)) **[CLICK]** On all 2,204,200 Python questions, the locked setting took 77 minutes. Shingling and MinHash took 18 minutes, and LSH plus evaluation took 60. The LSH phase wrote 105.6 gigabytes of shuffle, with peak task memory under one gigabyte. It pruned 99.97 percent of pairs and reached 3.78 percent recall at 10. The default 16-by-8 setting reached only 1.18 percent.

## Slide 12: Baseline Comparison (E5) (Jubayer, 9:55 to 10:55, about 120 words)
Is our pruning good compared with the alternatives? E5 uses Super User. Exact search blows up fast. It needs 4.9 million pairs at 10,000 questions and 98.8 million at 50,000. At 100,000 it did not run on our laptops. **[CLICK]** On a shared sample of 9,650 questions, our setting reaches 11.6 percent recall at 10 with about 78,000 candidates. Exact search with a Jaccard cutoff of 0.1 reaches 35.1 percent, but needs 3.67 million candidates, 47 times more. So exact search finds more, at a much higher cost. Spark's MinHashLSH gave only 99 candidates and 2.4 percent recall. It uses a stricter cutoff of 0.6, so it is not an equal-recall comparison. These are sample numbers, not comparable with the 3.78 percent full run.

## Slide 13: Scalability Analysis: Cores, Machines & Data (E8) (Jubayer, 10:55 to 11:55, about 120 words)
E8 measures scaling in three ways. **[CLICK]** First, cores. On one laptop with 25 percent of the data, going from 1 to 8 cores gives a 3.47 times speedup. **[CLICK]** That is 43 percent efficiency, down from 84 percent at 2 cores. ((The median task gets slower as cores share the laptop, and the longest task takes 19 percent of the run.)) Second, machines. Eight cores on Laptop A alone took 1,932 seconds. Using both laptops took 960 seconds, which is 2.01 times faster. **[CLICK]** Third, data size. Ten times more data took 6.09 times longer, while shuffle grew 10 times, from 11.6 to 115.9 gigabytes. ((The 100 percent run used speculation, and its three runs differed by 24 percent, so treat it as one measurement.))

## Slide 14: Limits: Operational Problems and Study Boundaries (Jubayer, 11:55 to 12:55, about 120 words)
Now the limits. First, three problems we hit on the cluster. **[CLICK]** One 100 percent run hung for over five hours on its last task. We never found the cause, so we stopped it and reran with speculation on. A Java update aborted our first scaling run, and a full disk lost another run's log. We repeated both. ((Our size limit also does not log what it drops.)) **[CLICK]** Second, what we did not measure. We do not know the recall cost of the size limit at full scale. Labels are incomplete, so precision is a lower bound. E4 and E5 used Super User. And the 24 million question time, about 11 hours, is an estimate, not a measurement. **[HANDOFF]** Satyam will now explain our headline recall.

## Slide 15: Error Analysis: Why Recall@10 Is 3.8% (Satyam, 12:55 to 14:10, about 160 words)
So why is recall at 10 only 3.8 percent? Is LSH failing, or is it the data? **[CLICK]** Look at the pink bars. Of 102,878 labelled pairs, 71.3 percent have title similarity below 0.2. In our S-curve, a pair at 0.2 has only about a 5 percent chance of becoming a candidate. A pair at 0.38 has about 50 percent. The red line shows measured recall rising as titles overlap more. **[CLICK]** When titles overlap well, at 0.8 or more, 96.2 percent of pairs reach the top ten, including all 92 identical titles. So LSH works when the titles are similar. Theory predicts 9.4 percent of pairs as candidates, and we emitted 8.3. We did not isolate the reason for that 1.1 point gap. Ranking then keeps 3,697 pairs in the top ten. That is 3.6 percent per pair, and 3.78 percent as our macro metric. So most misses are duplicates that share few title words. **[HANDOFF]** Navjot will conclude.

## Slide 16: Conclusions & Future Work (Navjot, 14:10 to 15:00, about 100 words)
**[CLICK]** To conclude. DupHunter pruned 99.97 percent of pairs across 2.2 million questions in 77 minutes on two laptops. Its behavior matched MinHash and LSH theory. We showed why the size limit is needed, why tag blocking fails, and how TF-IDF improves the top ranking. **[CLICK]** For future work, we would add semantic embeddings after the fast LSH filter, to reach duplicates with different wording. We would also log what the size limit drops, speed up band expansion, and run the full 24 million questions. ((Our code and a reproducible sample are on GitHub.)) **[HANDOFF]** Now each of us will say what we built.

## Slide 17: Individual Contributions (All four, 15:00 to 16:00, about 15 seconds each)
- **Satyam:** I built the streaming ETL, the time-oriented answer key, the shared evaluation library, the error analysis, the scaling analysis and the CI checks.
- **Iesrat:** I implemented shingling in E1, MinHash in E2, and banded LSH in E3 with the bucket hooks.
- **Navjot:** I implemented verification and TF-IDF in E4, tag blocking in E6, the E7 bucket study, the Laptop B setup, the E8 runs and the report assembly.
- **Jubayer:** I set up the Spark and HDFS cluster, ingested the Stack Overflow data, built the E5 baselines and ran the full core run. Thank you, we are happy to take questions.

## Delivery table (graphs to point at, click cues, transitions, rubric criteria)

| Slide | Speaker | Time | Point at | Clicks | Transition | Criteria addressed |
|---|---|---|---|---|---|---|
| Title | Satyam | 0:00 to 0:30 | Group name, topic and the one-sentence promise of the talk | none | Hands straight to the problem | Organization |
| 1 | Satyam | 0:30 to 1:15 | Log-scale bars: 2.43 trillion vs 740 million | click 1 bottleneck card, click 2 objective card | Problem becomes the pipeline's job: how was the data prepared? | Problem and motivation |
| 2 | Satyam | 1:15 to 2:00 | Yearly volume chart peak (2016); the ETL box; 102,878 pairs | click 1 ETL box, click 2 answer-key box | How will we judge any method on this data? | Dataset, preprocessing |
| 3 | Satyam | 2:00 to 2:55 | Three columns of study chips, then the four scorecard cards | click 1 scorecard heading and first three cards, click 2 amber precision card | Hand to Iesrat for the algorithms | Experimental design, metrics |
| 4 | Iesrat | 2:55 to 4:00 | Stage boxes C1 to C5, the row-wise banner (18.1 GB note), the four number tiles | click 1 stages C1 to C3, click 2 stages C4, C5 and hooks | What text do we hash? E1 | System design, algorithms |
| 5 | Iesrat | 4:00 to 4:45 | Red point (chosen) vs blue point (best AUC) | click 1 decision card | Are the signatures accurate? E2 | Methodology, experimental design |
| 6 | Iesrat | 4:45 to 5:20 | Solid vs dashed curves overlapping; n=128 row in the table | none | How to get candidates from signatures: E3 | Algorithms, analysis |
| 7 | Iesrat | 5:20 to 6:25 | Red (chosen) S-curve; three rows of the table | click 1 table, click 2 decision card | Hand to Navjot: what happens at full scale | Methodology, results |
| 8 | Navjot | 6:25 to 7:25 | Left bars (35% / 54.7% / 10.1%); runtime vs slowest-task bars | click 1 drop-common card, click 2 caveat card | Can tags make this cheaper? E6 | Results, challenges |
| 9 | Navjot | 7:25 to 8:15 | 60% fewer candidates vs 7.9% faster; 54.4% separated | click 1 runtime card, click 2 decision card | What can we do after LSH? E4 | Results and analysis |
| 10 | Navjot | 8:15 to 9:05 | Recall@10 bars flat, Recall@1 bars rising | click 1 exact Jaccard card, click 2 TF-IDF card | Hand to Jubayer: how it ran on the cluster | Results and analysis |
| 11 | Jubayer | 9:05 to 9:55 | Topology diagram; the four KPI tiles | click 1 topology, click 2 KPI tiles | Is that good against alternatives? E5 | System design, results |
| 12 | Jubayer | 9:55 to 10:55 | Candidate axis (log); our red marker vs exact search | click 1 fairness card | Does it scale? E8 | Results and analysis |
| 13 | Jubayer | 10:55 to 11:55 | Panel A speedup curve; panel B 1,932 to 960 s; panel C time vs shuffle | click 1 chart, click 2 cards A and B, click 3 card C | What went wrong and what we did not measure | Scalability, results |
| 14 | Jubayer | 11:55 to 12:55 | Left column of three operational problems, right column of three things not measured | click 1 left column, click 2 right column | Hand to Satyam: why is recall 3.8%? | Challenges and limitations |
| 15 | Satyam | 12:55 to 14:10 | Pink bars (share of pairs) and the red recall line | click 1 funnel card, click 2 validation card | Hand to Navjot to conclude | Analysis of results, limitations |
| 16 | Navjot | 14:10 to 15:00 | The four conclusion lines, then the four future-work lines | click 1 conclusions, click 2 future work | Each of us states what we built | Conclusions and future work |
| 17 | All four | 15:00 to 16:00 | Own card while speaking | none | Invite questions; appendix is ready | Individual contributions |

## Optional sentences and the strict 15:00 plan

Optional sentences are written inside `((double parentheses))`. The full script is 16:00 at 130 words a minute. The guidelines say 15 to 20 minutes and the course outline allots 15, so the only length that satisfies both is 15:00. If a rehearsal runs long, cut in this order until the total is 15:00. Every cut is repeated on the slide, so no required content item or grading criterion is lost, and none is a scientific limitation. The two honesty statements on slides 8 and 15, all handoffs and all limitations on slide 14 are never cut.

| Order | Slide | Optional sentence | Saves | Total after the cut |
|---:|---|---|---:|---|
| 1 | 6 | Doubling to 256 hashes would double memory and shuffle for a small gain. | 6 s | 15:54 |
| 2 | 7 | Those are sample numbers, so they are higher than the full run. | 6 s | 15:48 |
| 3 | 10 | The estimate runs slightly high. | 2 s | 15:46 |
| 4 | 13 | The 100 percent run used speculation, and its three runs differed by 24 percent, so treat it as one measurement. | 9 s | 15:37 |
| 5 | 14 | Our size limit also does not log what it drops. | 5 s | 15:32 |
| 6 | 16 | Our code and a reproducible sample are on GitHub. | 4 s | 15:28 |
| 7 | 1 | Duplicates split good answers across many pages, and moderators link them by hand. | 6 s | 15:22 |
| 8 | 2 | This chart shows questions per year, with a peak of 2.18 million in 2016. | 6 s | 15:16 |
| 9 | 8 | The biggest bucket alone holds 35 percent. | 3 s | 15:13 |
| 10 | 9 | We tried 72 groups built from frequent tag sets, and the single top tag. | 6 s | 15:07 |
| 11 | 11 | Laptop A is the master and NameNode, and also runs a worker. Laptop B is a worker and DataNode. | 9 s | 14:58 |
| 12 | 13 | The median task gets slower as cores share the laptop, and the longest task takes 19 percent of the run. | 9 s | 14:49 |

Cutting every optional sentence gives about 14:49. If that is under 15:00 in your own rehearsal, put back sentences from the end of the table, starting with order 1.
