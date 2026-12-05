# Data

Nothing in this folder is tracked by git except this file.

## Source

Stack Exchange Data Dump, release **2026-09-30** (September 30, 2026), on the Internet Archive:
<https://archive.org/details/stackexchange_20260930> (the item page states no licence; we did not verify the licence terms of this release).

| Site | File | Size | Download Date |
|---|---|---|---|
| Super User (development) | `superuser.com.7z` | 1.4 GB (1.31 GiB) | 2026-11-12 |
| Stack Overflow (main runs) | `stackoverflow.com.7z` | 68.9 GB (64.2 GiB) | Prior to 2026-11-18 on cluster Laptop A (exact date TBD by cluster owner) |

Note that the download links repeat the release folder name twice:

```
https://archive.org/download/stackexchange_20260930/stackexchange_20260930/superuser.com.7z
https://archive.org/download/stackexchange_20260930/stackexchange_20260930/stackoverflow.com.7z
```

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

## Expected layout

```
data/
├── raw/          downloaded .7z files
└── parquet/      cleaned tables written by src/etl
```
