#!/usr/bin/env bash
# Build the two supplementary guides (docs/guides/*.tex) into docs/guides/*.pdf.
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT_DIR}/docs/guides"
for name in evaluation_guide execution_guide; do
  if command -v tectonic >/dev/null 2>&1; then
    tectonic "${name}.tex"
  else
    pdflatex -interaction=nonstopmode -halt-on-error "${name}.tex"
    pdflatex -interaction=nonstopmode -halt-on-error "${name}.tex"
  fi
done
echo "Built docs/guides/evaluation_guide.pdf and docs/guides/execution_guide.pdf"
