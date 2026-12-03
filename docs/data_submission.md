# Data for the hand-in

The course outline (pages 2 and 5) lists the project **data** with the report and the code: all three are due on
December 4, and a team that misses one gets a grade of zero for every member on the project components. Neither the
outline nor the project guidelines say what the data deliverable must contain. This page records what exists, the
package we propose and the question for the instructor. Nothing here has been uploaded.

## What exists

| Item | Where | Size | Notes |
|---|---|---|---|
| Stack Exchange data dump, release 2026-09-30 (public, CC BY-SA 4.0) | Internet Archive, item `stackexchange_20260930` | `stackoverflow.com.7z` 68.9 GB, `superuser.com.7z` 1.4 GB | Not ours to redistribute; `scripts/download_data.sh` fetches it |
| Super User tables (posts without text, question text, post links) | `data/parquet/superuser/` on Satyam's laptop (Git ignores `data/`) | 320 MB | Rebuilt by the ETL commands in the README (`src.etl.parse_posts` and `parse_links`, about 51 s); counts in `results/dataset/superuser_etl/` |
| Super User answer key (14,639 pairs) | `data/answer_key/superuser/` on Satyam's laptop | 264 KB | Rebuilt by `python -m src.etl.answer_key` |
| Super User exports (`pairs_e1`, `python_sample`, `python_tags`) | `data/exports/superuser/` on Satyam's laptop | 34 MB | Rebuilt by `python -m src.etl.exports` |
| Stack Overflow `python` subset (2,204,200 questions) and its answer key (102,878 pairs) | Cluster HDFS (`/data/stackoverflow/posts_text`, `/data/answer_key/stackoverflow` in the commands of `results/e7_buckets/README.md`; `posts_text` also in `results/e6_blocking/README.md`); copies on teammates' laptops | Not measured (ask Md Jubayer Khan to run `hdfs dfs -du -h /data`) | The data the full-size results come from; it exists only on the team's machines |
| Core pipeline outputs (shingles, signatures, candidates, per-pair tables) | Cluster HDFS `/data/core_pipeline/stackoverflow/` (listed in `results/core_pipeline_summary.md`) | Not measured | Derived data, large (shuffle volume was 105 GB for one run) |
| Results and dataset profile | `results/` in this repository | 1.1 MB | Already public; includes `results/dataset_stats.md` |

## Proposed package (to confirm with the instructor)

1. A short `README_DATA.md`: source and licence, how each table is produced, schemas (`docs/CONTRACTS.md`), counts.
2. The Super User Parquet tables, answer key and exports (354 MB, already on one laptop).
3. The Stack Overflow `python` Parquet tables and answer key, copied out of HDFS with `hdfs dfs -get` by the member who
   owns the cluster, if the instructor wants the data behind the main results and the size is acceptable.
4. A `MANIFEST.sha256` with the size and checksum of every file.

The raw 68.9 GB dump is not part of the package; the download link and `scripts/download_data.sh` reproduce it.

## Question for the instructor

> The course outline lists the project data as a required file next to the report and the code. Our data is the public
> Stack Exchange data dump (68.9 GB for Stack Overflow). What should we submit as the data: (a) the processed Parquet
> tables of the `python` subset and the answer key, (b) a small sample plus the download and ETL scripts, or (c) only
> the link and the scripts? Is there a size limit in the D2L Dropbox?

## Staging package and open points

A local staging copy of items 1, 2 and 4 is built at `data/submission_package/` on Satyam's laptop (gitignored by `data/*`; **355 MB**, **269 files** verified by `MANIFEST.sha256`, plus `README_DATA.md`). Nothing has been uploaded to D2L yet.

- Who copies the Stack Overflow tables out of HDFS and how large they are (Md Jubayer Khan or Navjot Singh Shienh runs `hdfs dfs -du -h /data`).
- Instructor confirmation on options (a), (b) or (c) above and the D2L Dropbox size limit, which decides whether Stack Overflow HDFS tables are added or the Super User staging package / scripts are uploaded.
