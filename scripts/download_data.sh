#!/usr/bin/env bash
# Download a Stack Exchange site archive into data/raw/.
# Source: https://archive.org/details/stackexchange_20260930 (the item page states no licence; the licence terms were not verified)
# Dataset release: September 30, 2026 (stackexchange_20260930)
# Project download dates:
#   - superuser.com.7z: 2026-11-12
#   - stackoverflow.com.7z: downloaded on cluster Laptop A prior to 2026-11-18 (exact date TBD by cluster owner)
# Usage: scripts/download_data.sh superuser|stackoverflow
set -euo pipefail

RELEASE="stackexchange_20260930"
BASE="https://archive.org/download/${RELEASE}/${RELEASE}"

case "${1:-}" in
  superuser)     FILE="superuser.com.7z" ;;
  stackoverflow) FILE="stackoverflow.com.7z" ;;
  *) echo "Usage: $0 superuser|stackoverflow" >&2; exit 1 ;;
esac

OUT_DIR="$(cd "$(dirname "$0")/.." && pwd)/data/raw"
mkdir -p "$OUT_DIR"

# -C - resumes a partial download if the connection drops.
curl -L -C - -o "${OUT_DIR}/${FILE}" "${BASE}/${FILE}"
echo "Saved ${OUT_DIR}/${FILE}"
