# Similarity: shingles, MinHash, LSH

**Owner:** Iesrat Jahan (#7, #8, #9, #13, #27, #28). Navjot runs these scripts at full scale (#31).

| File | What it does | Experiment |
|---|---|---|
| `shingles.py` | Clean HTML, build shingle sets (word or character groups, optional removal of very common shingles) | E1 (#27) |
| `minhash.py` | MinHash signatures, our own code | E2 (#28) |
| `lsh.py` | LSH banding and candidate pairs, our own code | E3 (#13) |
| `lsh_study.py` | S-curve theoretical vs. measured comparison, (b, r) parameter study | E3 (#13) |
| `representation_study.py` | Exact-Jaccard comparison of text representations on labelled duplicate and random pairs; options in `configs/e1_representation.json` | E1 (#27) |
| `minhash_study.py` | MinHash accuracy against `sqrt(J(1-J)/n)` and cost for signature lengths 32 to 256 | E2 (#28) |
| `lsh_measure.py` | E3 on real questions: measured against predicted S-curve and the recall/candidates trade-off of each (b, r) | E3 (#13) |

**Our code vs. libraries:** all four are our own code. Spark `MinHashLSH` is used only as a baseline (see `src/evaluation`).

## Shingles

`shingles.py` reads C1 `posts_text` rows (`post_id`, `title`, `body`) and returns
C2 rows with `post_id`, `shingles`, and `code_shingles`. The two shingle columns
are arrays of deterministic, non-negative 31-bit hashes; HTML is removed from
question text, while `<code>` and `<pre>` contents are processed separately.
Transformations use Spark SQL functions, not Python UDFs.

```python
from src.similarity.shingles import ShingleConfig, build_shingles

result = build_shingles(posts_text, ShingleConfig(k=2))
```

From a terminal (reads C1 `posts_text`, writes C2 as Parquet):

```bash
python -m src.similarity.shingles --posts data/parquet/superuser/posts_text --out data/c2 \
    --representation word --k 1 --fields title
```

`--fields title` shingles only the title (the E1 choice), `--include-code` adds the code shingles to the
set, and `--drop-common-share 0.05` drops shingles that appear in more than that share of the questions.

`ShingleConfig` is frozen. Its `representation` can be `word` or `character`,
`k` selects the group size, and `drop_common_share` optionally removes shingles
appearing in more than that fraction of posts. For word shingles, a text shorter
than `k` tokens produces its individual tokens.

## MinHash

`minhash.py` computes signatures using the modular hash family
`h(x) = (a*x + b) mod 2,147,483,647`, with 31-bit-masked shingle inputs and
NumPy `int64` arithmetic. The pure NumPy API is `compute_signature(shingles,
n=128, seed=42)`. `build_signatures` applies it to a Spark DataFrame using
`mapPartitions` and returns C3 columns `post_id` and `signature`.

```python
from src.similarity.minhash import MinHashConfig, build_signatures

signatures = build_signatures(
    shingled_posts,
    MinHashConfig(n=128, seed=42),
)
```

From a terminal (reads C2, writes C3 as Parquet):

```bash
python -m src.similarity.minhash --shingles data/c2 --out data/c3 --n 128 --seed 42 \
    --created-from data/parquet/superuser/posts_text
```

`--created-from` is optional: it adds the `created` column from any Parquet with `post_id` and `created`, so
`lsh.py` orients each pair by date instead of by question ID.

An empty shingle set has `2,147,483,647` in every signature position; non-empty
values are in `[0, 2,147,483,647)`. The seeded coefficient sequence is
prefix-stable, so shorter signatures are prefixes of longer ones. Only the
`shingles` column is hashed; `code_shingles` is not used by MinHash.

## LSH

`lsh.py` bands MinHash signatures (Contract C3) and emits candidate duplicate pairs
with estimated Jaccard similarities (Contract C4).
The `b * r == n` signature values are split into `b` bands of `r` rows; posts that
share any band's bucket become candidate pairs. Only earlier questions are candidates
for newer questions.

```python
from src.similarity.lsh import LSHConfig, find_candidates, lsh_threshold, s_curve, size_limit

cfg = LSHConfig(b=16, r=8, n=128)  # r=8, threshold ≈ (1/16)^(1/8) ≈ 0.57
print(f"S-curve threshold: {lsh_threshold(cfg.b, cfg.r):.3f}")
print(f"P(detection | s=0.5): {s_curve(0.5, cfg.b, cfg.r):.4f}")

candidates = find_candidates(signatures, cfg)
# Returns Contract C4: dup_id (newer), cand_id (older), est_sim (float)
```

### Plug-in Hooks (Contract Items 1 and 2)

- **Contract Hook 1 (`--bucket-policy`):**
  Controls bucket sizing. Default policy is `size_limit(1000)`, which drops oversized
  buckets and logs them. Custom policies take a DataFrame `(band, bucket_key, id, created, signature)`
  and return a DataFrame with the same columns.
- **Contract Hook 2 (`--groups`):**
  Enables tag/topic blocking (Contract C9). Questions assigned to different groups
  never pair together.

```python
# Custom bucket policy (e.g., size limit of 500)
candidates = find_candidates(signatures, cfg, bucket_policy=size_limit(500))

# With tag blocking groups
candidates = find_candidates(signatures, cfg, groups=groups_df)
```

### Multi-pass Banding (`--bands-per-pass`)

For large datasets, `--bands-per-pass` controls how many bands are processed in each
map pass to control memory and shuffle footprint. The output is mathematically identical
across any `bands_per_pass` setting.

### CLI Usage

```bash
python -m src.similarity.lsh --input data/parquet/signatures --output data/parquet/candidates -b 16 -r 8
```

This example uses the command-line default `-b 16 -r 8`. The selected configuration of the full-scale run is `-b 32 -r 4`.

## LSH Parameter Study (Experiment E3)

`lsh_study.py` analyzes (b, r) configurations for signature length $n = b \cdot r = 128$.
It evaluates the predicted S-curve $1 - (1 - s^r)^b$ against empirical collision rates,
determines the 50% detection threshold, and benchmarks settings configured in `configs/e3_lsh.json`.

```python
from src.similarity.lsh_study import s_curve, measured_curve, lsh_threshold, run_study

# S-curve reference point
p = s_curve(0.5, b=32, r=4)  # ~0.8732

# Run full parameter study
run_study(config_path="configs/e3_lsh.json", output_dir="results/e3_lsh")
```

Settings, empirical S-curve data, and reports are saved to `results/e3_lsh/`.
The selected baseline configuration for full-scale runs is `b=32, r=4`.

## E1: text representation

`representation_study.py` measures, with exact Jaccard only, how similar labelled duplicates are and how well each
representation separates them from random pairs (median and quartiles, AUC, share of duplicates above 0.2 and 0.4,
shingles per question). Run it on the `pairs_e1` export; the result and the choice for E2 and E3 (word 1-grams of the
title) are in [results/e1_representation/README.md](../../results/e1_representation/README.md).

```bash
python -m src.similarity.representation_study --pairs data/exports/superuser/pairs_e1 \
    --config configs/e1_representation.json --out results/e1_representation
```

## E2: signature length

`minhash_study.py` compares the MinHash estimate with the exact Jaccard for n = 32, 64, 128 and 256 on labelled and
synthetic pairs, and measures time, size and memory. The measured spread follows `sqrt(J(1-J)/n)`; the choice is n = 128.
See [results/e2_signature/README.md](../../results/e2_signature/README.md).

```bash
python -m src.similarity.minhash_study --pairs data/exports/superuser/pairs_e1 \
    --posts data/exports/superuser/python_sample --out results/e2_signature
```

## E3 on real questions

`lsh_measure.py` measures the S-curve on labelled pairs and runs LSH with three settings on a Super User sample, scoring the
candidates with `src.evaluation.evaluate`. Result and choice (b = 32, r = 4; b = 64, r = 2 as the high-recall comparison):
[results/e3_lsh_real/README.md](../../results/e3_lsh_real/README.md).

```bash
python -m src.similarity.lsh_measure --pairs data/exports/superuser/pairs_e1 \
    --posts data/exports/superuser/python_sample --answer-key data/answer_key/superuser \
    --out results/e3_lsh_real
```
