#!/usr/bin/env bash
# Run the DupHunter pipeline on the submitted compact sample (DupHunter_Group4_Data.zip).
#
# It runs the same python -m commands as the READMEs (shingles, MinHash, LSH, evaluation, error analysis)
# and writes everything under --out. It never downloads data and never writes to results/.
#
# Usage (from a checkout or an unzipped DupHunter_Group4_Code.zip, with the virtual environment active):
#   bash scripts/run_sample.sh [--data DIR | --data-zip FILE] [--out DIR] [--with-e1] [--driver-memory SIZE]
#
# Options:
#   --data DIR            unzipped Data ZIP folder        (default: data/DupHunter_Group4_Data)
#   --data-zip FILE       the Data ZIP; it is unzipped into data/ first
#   --out DIR             output folder                   (default: data/sample_out)
#   --with-e1             also run the E1 text-representation study (optional; about 17 minutes)
#   --driver-memory SIZE  Spark driver memory             (default: 3g)
#   -h, --help            show this help
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DATA="${ROOT}/data/DupHunter_Group4_Data"
DATA_ZIP=""
OUT="${ROOT}/data/sample_out"
WITH_E1=0
MEMORY="3g"

usage() { sed -n '2,/^set -euo/p' "${BASH_SOURCE[0]}" | sed '$d' | sed 's/^# \{0,1\}//'; }
die() { echo "error: $*" >&2; exit 1; }

while [ $# -gt 0 ]; do
  case "$1" in
    --data) [ $# -ge 2 ] || die "--data needs a folder"; DATA="$2"; shift 2 ;;
    --data-zip) [ $# -ge 2 ] || die "--data-zip needs a file"; DATA_ZIP="$2"; shift 2 ;;
    --out) [ $# -ge 2 ] || die "--out needs a folder"; OUT="$2"; shift 2 ;;
    --driver-memory) [ $# -ge 2 ] || die "--driver-memory needs a size such as 3g"; MEMORY="$2"; shift 2 ;;
    --with-e1) WITH_E1=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) usage >&2; die "unknown option: $1" ;;
  esac
done

# ---- prerequisites ----------------------------------------------------------------------------
[ -d "${ROOT}/src/similarity" ] || die "run this script from the project (it expects src/ next to scripts/)"
PYTHON="${PYTHON:-python3}"
command -v "${PYTHON}" >/dev/null 2>&1 || die "python3 not found (install Python 3.10 or newer)"
"${PYTHON}" -c 'import sys; sys.exit(sys.version_info < (3, 10))' \
  || die "Python 3.10 or newer is needed (found $("${PYTHON}" -V 2>&1))"
"${PYTHON}" -c 'import pyspark, pandas, pyarrow, numpy' 2>/dev/null \
  || die "Python packages are missing: activate the virtual environment and run: pip install -r requirements.txt"
command -v java >/dev/null 2>&1 || die "Java not found (Spark needs Java 17 or similar)"

if [ -n "${DATA_ZIP}" ]; then
  [ -f "${DATA_ZIP}" ] || die "Data ZIP not found: ${DATA_ZIP}"
  command -v unzip >/dev/null 2>&1 || die "unzip not found"
  mkdir -p "${ROOT}/data"
  unzip -q -o "${DATA_ZIP}" -d "${ROOT}/data"
  DATA="${ROOT}/data/DupHunter_Group4_Data"
fi
for part in sample/python_sample sample/answer_key; do
  [ -d "${DATA}/${part}" ] || die "missing ${DATA}/${part} (unzip DupHunter_Group4_Data.zip into data/, or pass --data or --data-zip)"
done
if [ "${WITH_E1}" = 1 ]; then
  [ -d "${DATA}/sample/pairs_e1" ] && [ -f "${DATA}/configs/e1_representation.json" ] \
    || die "the E1 study needs ${DATA}/sample/pairs_e1 and ${DATA}/configs/e1_representation.json"
fi

# checksums of the Data ZIP files, when a checker is available
if [ -f "${DATA}/MANIFEST.sha256" ]; then
  if command -v shasum >/dev/null 2>&1; then CHECK=(shasum -a 256 -c); elif command -v sha256sum >/dev/null 2>&1; then CHECK=(sha256sum -c); else CHECK=(); fi
  if [ ${#CHECK[@]} -gt 0 ]; then
    (cd "${DATA}" && "${CHECK[@]}" MANIFEST.sha256 >/dev/null 2>&1) \
      || die "${DATA}/MANIFEST.sha256 does not match: the Data ZIP is damaged or was changed"
    echo "Data ZIP checksums: OK"
  else
    echo "note: no shasum or sha256sum found; skipping the Data ZIP checksum check"
  fi
fi

export PYSPARK_SUBMIT_ARGS="--driver-memory ${MEMORY} pyspark-shell"
if [ "$(uname -s)" = Darwin ] && [ -z "${SPARK_LOCAL_IP:-}" ]; then export SPARK_LOCAL_IP=127.0.0.1; fi
mkdir -p "${OUT}"
cd "${ROOT}"

step() { echo; echo "== $(date +%T) $1"; }

# ---- the pipeline (the same commands as the README and the Execution Guide, Path A) -----------
step "1/5 shingles"
"${PYTHON}" -m src.similarity.shingles --posts "${DATA}/sample/python_sample" \
  --out "${OUT}/shingles" --representation word --k 1 --fields title

step "2/5 MinHash (128 hashes)"
"${PYTHON}" -m src.similarity.minhash --shingles "${OUT}/shingles" --out "${OUT}/signatures" \
  --n 128 --seed 42 --created-from "${DATA}/sample/python_sample"

step "3/5 LSH (32 bands of 4 rows)"
"${PYTHON}" -m src.similarity.lsh --input "${OUT}/signatures" --output "${OUT}/candidates" -b 32 -r 4

step "4/5 evaluation"
"${PYTHON}" -m src.evaluation.evaluate --candidates "${OUT}/candidates" \
  --answer-key "${DATA}/sample/answer_key" --universe "${DATA}/sample/python_sample" \
  --out "${OUT}/metrics.csv" --experiment sample_check --settings '{"b": 32, "r": 4}' \
  --per-pair-out "${OUT}/per_pair" --posts-text "${DATA}/sample/python_sample" \
  --shingles "${OUT}/shingles"

step "5/5 error analysis"
"${PYTHON}" -m src.evaluation.errors --per-pair "${OUT}/per_pair" --out "${OUT}/error_analysis" \
  --bands 32 --rows 4

if [ "${WITH_E1}" = 1 ]; then
  step "optional: E1 text-representation study (slow)"
  "${PYTHON}" -m src.similarity.representation_study --pairs "${DATA}/sample/pairs_e1" \
    --config "${DATA}/configs/e1_representation.json" --out "${OUT}/e1"
fi

echo
echo "Done. Results are in ${OUT}"
echo "  metrics:        ${OUT}/metrics.csv   (expected recall@10 about 0.1169, reduction_ratio about 0.99895)"
echo "  error analysis: ${OUT}/error_analysis/"
[ "${WITH_E1}" = 1 ] && echo "  E1 options:     ${OUT}/e1/options.csv"
exit 0
