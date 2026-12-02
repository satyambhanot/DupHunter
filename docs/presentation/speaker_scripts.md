# Speaker scripts (draft)

Draft text for the recorded presentation, one block per slide. The same text is in the notes of `deck.pptx`. Slide numbers
here count from the first content slide; the title slide comes first, so in the PowerPoint file every number is one higher. Each presenter should rewrite their own parts in
their own words and check every number against the slide. Times are the allocations in `docs/slides/deck.md`
(about 2 words per second; at a steady 130 words a minute the full script lasts about 16 minutes, so check your own recording). The video must be 15 to 20 minutes and every member must speak. Total here: 16:55.

Satyam Bhanot: title and slides 1 to 4 (0:00 to 3:50), slide 16 (15:05 to 15:55).
Iesrat Jahan: slides 5 to 8 (3:50 to 7:40). Navjot Singh Shienh: slides 9 to 11 (7:40 to 10:55).
Md Jubayer Khan: slides 12 to 15 (10:55 to 15:05). Everyone: slide 17 (15:55 to 16:55, 15 seconds each).

---

## Title (Satyam, 0:00 to 0:20, about 40 words)
Hello, we are group 4. Our project is DupHunter. It finds duplicate questions on Stack Overflow using MinHash and
locality-sensitive hashing, which we wrote ourselves on Apache Spark. I am Satyam, and with me are Iesrat, Navjot and
Jubayer. In the next seventeen minutes we cover the problem, the data, our methods, results on a two-laptop cluster, and who did what.

## Slide 1: Problem (Satyam, 0:20 to 1:10, about 100 words)
Stack Overflow has more than 24 million questions in this data release, and people keep asking the same thing in
different words. Moderators close a question as a duplicate only after someone notices the match. Finding
duplicates when a question is posted would save everyone time. The hard part is scale. Our python subset has about
2.2 million questions, so comparing every pair means about 2.4 trillion comparisons. At ten thousand comparisons a
second, that is about seven and a half years. Our goal is a distributed pipeline on Spark that avoids comparing
almost all pairs, and accepts that it will miss some duplicates.

## Slide 2: Big data and ETL (Satyam, 1:10 to 2:00, about 100 words)
The data is the Stack Exchange archive. It is 68.9 gigabytes compressed, so volume is real. It has text, HTML with
code blocks, and links between posts, so it has variety too. Super User, with about 517 thousand questions, is a
small site in the same format that we used for development. We wrote an ETL that streams the XML out of the archive
without unpacking it, and writes three Parquet tables split by year: post records, question text and post links.
Memory stays constant however large the archive is. Titles are short, and bodies mix prose with code, so we keep code in a separate stream from the words.

## Slide 3: Answer key (Satyam, 2:00 to 2:45, about 90 words)
To measure results we need known duplicates. Moderators link duplicates, and we use those links as the answer key.
For each link we put the newer question first, using the creation time. Links with equal timestamps are dropped,
and so are links where a question is missing. About 2.6 percent of Super User questions are labelled duplicates.
Our python subset of Stack Overflow has 102,878 labelled pairs. The chart shows questions per year on Super User. These pairs are the ground truth for every experiment that follows.

## Slide 4: Evaluation (Satyam, 2:45 to 3:50, about 130 words)
Our main metric is Recall at K. For each duplicate question, we ask whether its original is in the top K candidates,
and we average over questions. Precision at K divides by K and is only a lower bound, because many true duplicates
were never labelled. The reduction ratio tells us how much work we saved: it is the share of all question pairs
that we do not have to compare. We also report MAP and NDCG at 10. One evaluation command reads our candidate
files and writes one row of metrics per run, so every experiment is measured the same way. For example, if the original is ranked third, it counts as a hit for K of 5 and 10, but not for K of 1. A question with no candidates counts as zero.

## Slide 5: Pipeline (Iesrat, 3:50 to 4:40, about 100 words)
Our pipeline has four stages. Raw text becomes shingles, shingles become MinHash signatures, and signatures go
through LSH to give candidate pairs. All four stages are our own code. We use Spark's MinHashLSH only as a baseline
to compare against. Spark DataFrames read, group and write the data, and our own Python code, using NumPy, runs
inside mapPartitions to build signatures and pairs. There is also an option to split the bands into passes to save
memory, although the full runs used one pass. Each stage reads and writes Parquet tables with fixed columns, so a stage can be repeated on its own, and team members could work on different stages at the same time.

## Slide 6: Shingling, E1 (Iesrat, 4:40 to 5:35, about 110 words)
Shingling turns a question into a set of items. We strip the HTML, and we keep code blocks in a separate stream. In
experiment E1 we compared 14 ways of cutting the text. Title and body with common words dropped gave the best AUC,
0.957, but few duplicates share enough of those shingles. We chose word one-grams from the title only. With them,
35 percent of duplicate pairs reach a Jaccard similarity of 0.2, random pairs share almost nothing, and each
question has only about ten shingles, so everything after is cheaper. Word one-grams of the title are cheap: signatures, buckets and the exact check are all smaller. The price is that titles hold few words, which limits recall, as we will see.

## Slide 7: MinHash, E2 (Iesrat, 5:35 to 6:30, about 110 words)
MinHash turns each set into a short signature. We use a family of simple modular hash functions, and the chance
that two signatures agree at one position equals the Jaccard similarity of the sets. In experiment E2 we tried
signature lengths of 32, 64, 128 and 256. The error follows the theory closely. At similarity 0.5 and length 128,
the measured spread is 0.049 against 0.044 in theory. We chose 128: it is accurate enough and takes only one
kilobyte per question. A fixed seed means a short signature is a prefix of a longer one. A signature is the smallest hash value at each position, so one pass over the shingles gives it, with no shuffle. Signing five thousand questions took about half a second on one core.

## Slide 8: LSH, E3 (Iesrat, 6:30 to 7:40, about 140 words)
LSH splits a signature into b bands of r rows. Two questions become candidates if they match in at least one band,
with probability one minus one minus s to the r, to the b. We tried three settings on Super User. With b equal 16
we find almost nothing. With b equal 64 and r equal 2 we reach 29.8 percent recall but create 3.9 million candidates
for only 9,583 questions. We chose b equal 32 and r equal 4: 99.8 percent of pairs are never compared, and recall
at 10 is 11.5 percent. Measured curves follow theory within one to three points. We repeated this on 9,574 Stack
Overflow questions and reached the same choice. The threshold is roughly where the S-curve rises; for b 32 and r 4 it is about 0.42. Most labelled duplicates are below that, which helps explain the low recall.

## Slide 9: Big buckets, E7 (Navjot, 7:40 to 8:45, about 130 words)
Some buckets get very big, because popular words put many questions together. A bucket of ten thousand questions
means about 50 million pairs for one executor to build. Without a limit, just 659 of 46 million buckets would hold
almost 90 percent of all bucket pairs. Our size limit counts each bucket and drops the ones over 1,000 before any
pair is built. We also tried dropping the most common shingles. That run was faster and had higher recall, but it
also had no size limit and changed the shingles, so the two runs are not a fair comparison. We have not measured
the recall lost to the size limit alone. For the core and scaling runs we use the size limit alone.

## Slide 10: Tag blocking, E6 (Navjot, 8:45 to 9:45, about 120 words)
Another idea is to compare only questions in the same tag group, using frequent tag sets found with the SON
algorithm. Groups are added to the bucket keys, so questions from different groups never meet. This cut candidates by
60 percent, but run time by only 8 percent, and Recall at 10 fell from 3.8 to 2.7 percent. Using the single most
frequent tag cut candidates by 68 percent and time by 23 percent, but recall was 2.4 percent. The reason is that
the assumption often fails: 54 percent of labelled duplicate pairs fall into different groups. The lesson is that an idea that saves work can cost more recall than it is worth when its assumption fails.

## Slide 11: Verification, E4 (Navjot, 9:45 to 10:55, about 140 words)
LSH only gives an estimate of the similarity. In verification we fetch the real shingle sets and compute the exact
Jaccard similarity, then rank the candidates again. We compared three rankings: the MinHash estimate, exact
Jaccard, and TF-IDF cosine similarity. Exact Jaccard changes the top candidate for 17.7 percent of questions, so
the estimate does overstate similarity. But Recall at 10 stays at about 11.5 percent for all rankers on 4,107
questions. Recall at 1 is 8.9 percent for the estimate, 8.7 for exact
Jaccard, 10.0 for TF-IDF on titles and 10.5 with bodies. Verification is cheap, because it only runs on candidates that LSH has already kept.

## Slide 12: Cluster (Jubayer, 10:55 to 11:45, about 100 words)
We ran the full experiments on two laptops joined by a wired gigabit link. Laptop A, an Intel i7, runs the Spark
master, the HDFS name node, a worker and a data node. Laptop B, an AMD Ryzen 7, runs a worker and a data node. Both
have 16 gigabytes. We use Spark 3.5.3 and Hadoop 3.3.6, with two copies of each block. In the full core run Laptop A
gave 8 cores and Laptop B 4 cores. Each stage saves its output, so any stage can be repeated alone. Spark event logs go to HDFS, and they are the source of every run time, stage time and shuffle size in our scaling results.

## Slide 13: Baselines, E5 (Jubayer, 11:45 to 12:45, about 120 words)
We compared our LSH with exact search and Spark's MinHashLSH on one shared sample of 9,650 Super User
questions. Exact search reaches Recall at 10 of 35.1 percent, on this sample, which shows how limited title words are. Our b equal 32 setting reaches 11.6 percent with 47 times fewer candidates. The b equal 64 setting
comes close to exact search but removes almost no candidates. Spark's version returns only 99 candidates, mostly
because of its 0.6 similarity cutoff. We did not compare run times, because two runs of the same command differed
by up to 4.6 times. Exact search itself only reaches about 35 percent, because only 68.5 percent of labelled pairs share enough title words to pass its 0.1 similarity cutoff.

## Slide 14: Scalability, E8 (Jubayer, 12:45 to 14:05, about 160 words)
For scaling, we used a quarter of the data. On one laptop, 8 cores were 3.47 times faster than one core, and
efficiency falls from 84 percent to 43 percent. Three stages take almost 90 percent of the time, and the longest task
alone is 19 percent of the 8-core run. Two laptops with 8 cores each took 960 seconds, against 1,932 for the Intel
laptop alone. For data size, we ran 10, 25, 50 and 100 percent on both laptops. The times were 602, 1,073, 2,104 and
3,664 seconds. Ten times the data took 6.09 times as long. One caution: only the 100 percent runs used Spark
speculation, after a restart, and an earlier attempt had stalled. So the full-size time is not precise. The median task also slowed from 1.5 to 2.4 seconds on 8 cores, which suggests that tasks compete for a resource, although we could not tell which. Shuffle output grew in step with the data, from 11.6 to 115.9 gigabytes.

## Slide 15: Challenges and limitations (Jubayer, 14:05 to 15:05, about 120 words)
We had three challenges. Very large buckets, handled by the size limit. A 100 percent run that hung on its last
task for hours; we do not know why, so we restarted both laptops and repeated it. And an automatic update that
replaced Java during a run, so we restarted and ran that test again. The main limitation is the text. We use only
title words, and 71 percent of labelled pairs have a title similarity under 0.2, so recall is low. Labels are
incomplete, our baseline comparison uses Super User, and the recall lost to the size limit alone is not measured. We state the same limits in the report.

## Slide 16: Conclusions and future work (Satyam, 15:05 to 15:55, about 100 words)
To conclude, on the full python subset our LSH rules out 99.97 percent of all pairs and reaches Recall at 10 of
3.8 percent. Theory holds: measured curves are within one to three points. Scaling is real but limited: 3.47 times
on eight cores, and ten times the data took 6.09 times as long. For future work we would test text where duplicates
overlap more, or embeddings, measure the recall lost to the size limit, speed up our LSH, and run on all of Stack
Overflow. Our code and instructions are on GitHub. The main obstacle to better recall is the text.

## Slide 17: Contributions (everyone, 15:55 to 16:55, 15 seconds each)
- Satyam: I built the ETL, the dataset profile and answer key, the evaluation library and error analysis, the
  scaling scripts and analysis, and the repository checks.
- Iesrat: I built shingling, MinHash and banded LSH, including the hooks for bucket policies and groups.
- Navjot: I built exact verification and TF-IDF re-ranking, SON and tag blocking, the big-bucket comparison, the
  Laptop B cluster setup, and I ran the scaling tests and the Stack Overflow E3 measurement. I also assembled the report.
- Jubayer: I set up the Spark and HDFS cluster on Laptop A, loaded the Stack Overflow data, built the exact and
  Spark baselines, recorded the full core run and produced the Stack Overflow dataset profile.
