# Data

Nothing in this folder is tracked by git except this file.

## Source

Stack Exchange Data Dump, release **2026-09-30** (September 30, 2026), on the Internet Archive:
<https://archive.org/details/stackexchange_20260930> (the item page states no licence; we did not verify the licence terms of this release).

| Site | File | Size | Download Date |
|---|---|---|---|
| Super User (development) | `superuser.com.7z` | 1.4 GB (1.31 GiB) | 2026-11-12 |
| Stack Overflow (main runs) | `stackoverflow.com.7z` | 68.9 GB (64.2 GiB) | 2026-11-12 on cluster Laptop A |

Note that the download links repeat the release folder name twice:

```
https://archive.org/download/stackexchange_20260930/stackexchange_20260930/superuser.com.7z
https://archive.org/download/stackexchange_20260930/stackexchange_20260930/stackoverflow.com.7z
```

The dataset **snapshot** is September 30, 2026; the **download** date is November 12, 2026.

The full raw archive (68.9 GB) and the full processed Stack Overflow tables (3.3 GB) are not part of the hand-in: the
instructor confirmed in writing that a link or reference is sufficient. The hand-in carries a compact Data ZIP instead
(download script, sample IDs, a 50,000-question Super User sample, and rebuild instructions; see
`docs/data_submission.md`). The approval does not cover the dataset licence or redistribution terms.

Use `scripts/download_data.sh superuser` or `scripts/download_data.sh stackoverflow`.

## Tables we use

Only `Posts` (`Posts.xml`) and `PostLinks` (`PostLinks.xml`). All other tables in the dump are skipped.

## Rebuilding processed Parquet tables

From the repository root (with `.venv` active and `7z` installed):

```bash
./scripts/download_data.sh superuser
python -m src.etl.parse_posts --archive data/raw/superuser.com.7z --site superuser --output data/parquet/superuser
python -m src.etl.parse_links --archive data/raw/superuser.com.7z --site superuser --output data/parquet/superuser
python -m src.etl.answer_key --parquet-root data/parquet/superuser --output data/answer_key/superuser
python -m src.etl.exports --parquet-root data/parquet/superuser --answer-key data/answer_key/superuser \
    --output data/exports/superuser --tag ""
```

For Stack Overflow (`python` subset), use `./scripts/download_data.sh stackoverflow` and pass `--tag-filter python` to `src.etl.parse_posts` (see `src/etl/README.md` and `scripts/cluster/run_etl_full.sh`).

Step-by-step paths (run the sample, rebuild on one computer, run the two-computer cluster) are in the Execution Guide, `docs/guides/execution_guide.tex`.

## Expected layout

```
data/
├── raw/          downloaded .7z files
└── parquet/      cleaned tables written by src/etl
```
