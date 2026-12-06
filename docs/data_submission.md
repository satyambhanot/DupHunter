# Data for the hand-in

The course outline (pages 2 and 5) lists the project **data** with the report and the code: all three are due on
December 4. Professor Karami confirmed in writing that a link or reference to the dataset is sufficient: we do **not**
need to upload the 68.9 GB raw archive or the 3.3 GB processed Stack Overflow Parquet tables.

## Submission scope

The compact scope below is **instructor-approved**. The message itself is private and is not stored in the repository
(the team keeps a copy with its submission records; issue #124 quotes it). The approval settles what to submit. It does
not confirm the dataset licence or any redistribution terms, which the team did not verify. The four items the
instructor asked for are:

1. A link/reference to the dataset: Stack Exchange Data Dump, release **2026-09-30** (September 30, 2026),
   <https://archive.org/details/stackexchange_20260930> (the item page states no licence; we did not verify the licence terms of this release).
2. `scripts/download_data.sh` documenting the `stackexchange_20260930` release and download dates (`superuser.com.7z`:
   2026-11-12; `stackoverflow.com.7z`: 2026-11-12 on cluster Laptop A).
3. Exact sample IDs corresponding to the submitted sample records (plus E5 shared sample IDs `results/e5_baselines/sample_ids.csv`).
4. A small processed sample so the pipeline runs quickly (`python_sample`: 50,000 Super User questions; `answer_key`:
   14,639 duplicate pairs; `pairs_e1`: 4,000 labelled/random pairs).
5. Clear `README` instructions for running the sample and rebuilding the full processed tables from the raw download.

Two dates must not be confused: the dataset **snapshot** is September 30, 2026 (release `stackexchange_20260930`), and the
**download** date is November 12, 2026.

`bash scripts/run_sample.sh` runs the sample workflow with prerequisite checks. Two supplementary guides, built from `docs/guides/*.tex` with `bash scripts/build_guides.sh` (and added to the hand-in by `package_submission.py --guides`), walk an evaluator through
this: the **Evaluation Guide** (section "Dataset Submission and Instructor-Approved Scope", with a requirement-to-evidence
matrix) and the **Execution Guide** (Path A: run the sample; Path B: rebuild the full tables on one computer; Path C:
the two-computer Spark and HDFS cluster).

## Compact data archive (`DupHunter_Group4_Data.zip`)

Built under `data/final_submission/DupHunter_Group4_Data.zip` (gitignored by `data/*`) with:

- `README_DATA.md` (source link, version/dates, inventory, sample commands, full ETL rebuild instructions)
- `scripts/download_data.sh`
- `configs/sample.json`, `configs/e1_representation.json`
- `sample/python_sample/` (50,000 Super User questions), `sample/answer_key/` (14,639 pairs), `sample/pairs_e1/` (4,000 pairs)
- `sample_ids/superuser_python_sample_ids.csv` (50,000 IDs), `sample_ids/superuser_pairs_e1_ids.csv` (4,000 pair IDs), `sample_ids/e5_shared_sample_ids.csv` (9,650 IDs; only 43% lie inside `python_sample`, so E5 needs the full Super User tables)
- `MANIFEST.sha256`

## Full-dataset artifacts (not required for upload)

- Raw archives (`stackoverflow.com.7z` 68.9 GB, `superuser.com.7z` 1.4 GB): reproduced via `scripts/download_data.sh`.
- Full processed Parquet tables: Stack Overflow `python` subset (`posts_text` 1.8 GB, `posts_meta` 1.6 GB, `answer_key`
  1.8 MB; 3.3 GB logical on cluster HDFS) and Super User full Parquet (`320 MB`); reproduced via `README.md` and `src/etl/README.md`.
