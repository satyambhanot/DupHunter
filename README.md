# DupHunter

Finding duplicate questions on Stack Overflow at scale with our own MinHash and LSH on a Spark cluster.

ENSF 612: Engineering Large-Scale Data Analytics Systems, Fall 2026 (University of Calgary), Group 4.

## Research questions

1. **Q1 (core).** How many known duplicates can our MinHash and LSH system find, and how close does it come to an exact search that checks every pair?
2. **Q2 (core).** Do MinHash and LSH behave the way the course theory predicts on real questions, and which settings give the best balance between missed duplicates and wasted work?
3. **Q3 (core).** What slows the system down as it grows (oversized buckets, data moved between machines, memory), and how does run time change with more cores, a second machine, and more data?
4. **Q4.** Does grouping questions by frequent tag sets, found with SON, save work without losing many duplicates?

The plan is in the [revised proposal](docs/proposal/ENSF612_Project_Proposal_v3.pdf) and the [work plan](docs/work_plan.md).

## Experiments

| Exp. | Stage | Workstream | Issue |
|---|---|---|---|
| E1 | Text representation (shingles) | WS2 | #27 |
| E2 | MinHash signature length | WS2 | #28 |
| E3 | LSH settings and S-curve | WS2 | #13 |
| E4 | Checking and ranking candidates | WS3 | #29 |
| E5 | Baselines: exact search, Spark `MinHashLSH` | WS4 | #10, #11 |
| E6 | SON tag blocking (secondary) | WS3 | #16, #17 |
| E7 | Big LSH buckets (skew) | WS3 | #30 |
| E8 | Scaling: cores, machines, data size | WS1 (scripts, analysis), WS4 (runs) | #15, #32 |

## Team and workstreams

Four workstreams of about 50 hours each; every file has one owner and the workstreams talk only through the
data formats in [docs/CONTRACTS.md](docs/CONTRACTS.md). Rules, ownership and signatures are in
[docs/CONVENTIONS.md](docs/CONVENTIONS.md).

| Workstream | Member | Laptop | Main output |
|---|---|---|---|
| WS1 Data foundation and evaluation | Satyam Bhanot | lighter, Super User in local mode | ETL, dataset profile and answer key, evaluation library, scaling scripts, error analysis |
| WS2 Similarity engine | Iesrat Jahan | lighter, Super User in local mode | Shingles, MinHash, LSH, E1 to E3 |
| WS3 Candidate refinement and blocking | Navjot Singh Shienh | AMD Ryzen 7 5800H, cluster Laptop B | Check and rank, big buckets, SON and tag blocking |
| WS4 Cluster, baselines and scale | Md Jubayer Khan | Intel i7-13650HX, cluster Laptop A | Cluster, Stack Overflow data, baselines, full-scale and scaling runs |

## Repository layout

```
DupHunter/
├── docs/                 Proposal, work plan, conventions, contracts, setup
├── configs/              Experiment settings (seeds, sizes, LSH settings), one file per experiment
├── data/                 Raw and processed data (not tracked by git, see data/README.md)
├── src/
│   ├── etl/              Stream the .7z dump, XML to Parquet, dataset profile, answer key
│   ├── similarity/       Shingles, MinHash, LSH (E1, E2, E3)
│   ├── verification/     Exact check, ranking, big buckets (E4, E7)
│   ├── blocking/         SON frequent tag sets, tag blocking (E6)
│   ├── evaluation/       Metrics, evaluation command line, error analysis
│   ├── baselines/        Exact search and Spark MinHashLSH (E5)
│   └── scaling/          Scaling test commands, event-log parser, Amdahl fit (E8)
├── scripts/              Data download, cluster scripts, scaling runs, README and submission checks
├── notebooks/            Exploration and plots
├── tests/                Unit tests (one folder per module)
└── results/              One folder per experiment (e1_representation, ..., e8_scaling)
```

## Contributing

All changes go through pull requests into `dev`, and the linter and tests must pass. See [CONTRIBUTING.md](CONTRIBUTING.md) and [docs/CONVENTIONS.md](docs/CONVENTIONS.md).

## Getting started

Requirements: Python 3.10 or newer and Java 17 (Spark 3.5.3 runs on it). The cluster uses Hadoop 3.3.x and
Spark 3.5.x (see [docs/cluster_setup.md](docs/cluster_setup.md)). On Windows use WSL2 and keep
the project inside the WSL file system.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
pre-commit install                     # runs the linter on every commit
pytest                                 # unit tests; they start a small local Spark session
./scripts/download_data.sh superuser   # small site (about 1.4 GB) for development
```

To run the whole pipeline on the submitted compact sample without any download (about 2.5 minutes), unzip
`DupHunter_Group4_Data.zip` into `data/` and run `bash scripts/run_sample.sh` (`--help` lists the options; `--with-e1`
adds the slow, optional E1 study).

## Reproducing the results

Every script takes its input, output and Spark master as arguments (see [docs/dev_setup.md](docs/dev_setup.md)),
and the settings of every experiment are in `configs/`. The commands below run Super User on a laptop. Give Spark
more memory than its default first, or the evaluation of the full site runs out of it:

```bash
export PYSPARK_SUBMIT_ARGS="--driver-memory 3g pyspark-shell"   # 8 GB laptop; 6g on 16 GB
```

**Keep your own runs out of `results/`.** `results/metrics.csv`, `results/error_analysis/` and the other files
there hold the project's recorded results, so the commands below write to `data/`, which git ignores.

The stages, in order:

1. **ETL.** Stream the archive into Parquet, one pass per table (needs `7z`: `brew install p7zip` or
   `apt install p7zip-full`), then the dataset profile, the answer key and the small exports:
   ```bash
   python -m src.etl.parse_posts --archive data/raw/superuser.com.7z --site superuser --output data/parquet/superuser
   python -m src.etl.parse_links --archive data/raw/superuser.com.7z --site superuser --output data/parquet/superuser
   python -m src.etl.profile --parquet-root data/parquet/superuser --site "Super User" --output results/dataset_stats.md
   python -m src.etl.answer_key --parquet-root data/parquet/superuser --output data/answer_key/superuser
   python -m src.etl.exports --parquet-root data/parquet/superuser --answer-key data/answer_key/superuser \
       --output data/exports/superuser --tag ""
   ```
   Details and the results of the Super User run are in [src/etl/README.md](src/etl/README.md).
2. **Similarity.** Shingles (title words, the project's setting), MinHash signatures and LSH candidates:
   ```bash
   python -m src.similarity.shingles --posts data/parquet/superuser/posts_text --out data/parquet/shingles \
       --representation word --k 1 --fields title
   python -m src.similarity.minhash --shingles data/parquet/shingles --out data/parquet/signatures \
       --n 128 --seed 42 --created-from data/parquet/superuser/posts_text
   python -m src.similarity.lsh --input data/parquet/signatures --output data/parquet/candidates -b 32 -r 4
   ```
   `-b 32 -r 4` is the selected configuration of the full-scale run. The command-line default is the
   baseline `-b 16 -r 8`. To reproduce the default, use `-b 16 -r 8` here and the same values in step 3.
   See [src/similarity/README.md](src/similarity/README.md).
3. **Evaluation.** Candidates against the answer key (one metrics row per run, plus the per-pair table), then the
   error analysis. `--posts-text` and `--shingles` fill the tags, body length and exact similarity; without them
   the error analysis skips those three breakdowns.
   ```bash
   python -m src.evaluation.evaluate --candidates data/parquet/candidates --answer-key data/answer_key/superuser \
       --out data/metrics.csv --experiment E3 --settings '{"b": 32, "r": 4}' --n-questions 516669 \
       --per-pair-out data/per_pair --posts-text data/parquet/superuser/posts_text --shingles data/parquet/shingles
   python -m src.evaluation.errors --per-pair data/per_pair --out data/error_analysis --bands 32 --rows 4
   ```
   See [src/evaluation/README.md](src/evaluation/README.md).
4. **Scaling.** Run on the cluster by the cluster owners with `python -m src.scaling.run_scaling --test A --dry-run`
   (or `scripts/run_scaling.sh`); the run table comes from `scripts/parse_eventlogs.py`:
   [src/scaling/README.md](src/scaling/README.md).

`python scripts/check_readme.py` checks that every `python -m src...` command in the READMEs exists and answers
`--help`; the tests run it too. Each module README says which code is ours and which is a library.

## Data

Stack Exchange Data Dump, release 2026-09-30, from the Internet Archive
(<https://archive.org/details/stackexchange_20260930>). The item page states no licence and we did not verify the licence terms of this release, so check Stack Exchange's current terms before reusing the data.

The dataset **snapshot** is September 30, 2026, and the team downloaded the archives on November 12, 2026
(`scripts/download_data.sh` records both). The instructor confirmed in writing that a link or reference to the dataset
is sufficient, so the 68.9 GB raw Stack Overflow archive and the 3.3 GB processed tables are not part of the hand-in.
A compact Data ZIP carries the download script, the sample IDs, a 50,000-question Super User sample that runs the whole
pipeline in a few minutes, and the rebuild instructions ([data/README.md](data/README.md),
[docs/data_submission.md](docs/data_submission.md)). That approval does not cover the dataset licence or
redistribution terms.

Two supplementary guides, written in LaTeX in [docs/guides/](docs/guides/) and built with `bash scripts/build_guides.sh`:
the **Evaluation Guide** (what was submitted and how to check it) and the **Execution Guide** (Path A: run the sample;
Path B: rebuild the full tables on one computer; Path C: the two-computer Spark and HDFS cluster).
