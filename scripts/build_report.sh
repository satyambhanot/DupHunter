#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
REPORT_DIR="${ROOT_DIR}/docs/report"

python "${ROOT_DIR}/scripts/check_report.py" --main "${REPORT_DIR}/main.tex" --bib "${REPORT_DIR}/refs.bib"

# Public build (default): docs/report/main.pdf, cover page with names only.
# Private build (REPORT_PRIVATE=1): also docs/report/main_submission.pdf with the UCIDs from the
# gitignored docs/report/private_info.tex (template: private_info.example.tex).
cd "${REPORT_DIR}"
if command -v tectonic >/dev/null 2>&1; then
  tectonic --keep-logs main.tex
elif command -v pdflatex >/dev/null 2>&1; then
  pdflatex -interaction=nonstopmode -halt-on-error main.tex
  bibtex main
  pdflatex -interaction=nonstopmode -halt-on-error main.tex
  pdflatex -interaction=nonstopmode -halt-on-error main.tex
else
  echo "Error: neither tectonic nor pdflatex is installed." >&2
  exit 1
fi

if [ "${REPORT_PRIVATE:-0}" = "1" ]; then
  if [ ! -f private_info.tex ]; then
    echo "Error: REPORT_PRIVATE=1 needs docs/report/private_info.tex (copy private_info.example.tex)." >&2
    exit 1
  fi
  for name in Satyam Iesrat Navjot Jubayer; do
    if ! grep -Eq "^\\\\def\\\\ucid${name}\\{[0-9]{6,10}\\}" private_info.tex \
       || grep -Eq "^\\\\def\\\\ucid${name}\\{0+\\}" private_info.tex; then
      echo "Error: private_info.tex must define \\ucid${name} as the real UCID (digits only)." >&2
      exit 1
    fi
  done
  printf '\\input{private_info}\n\\input{main}\n' > main_submission.tex
  if command -v tectonic >/dev/null 2>&1; then
    tectonic --keep-logs main_submission.tex
  else
    pdflatex -interaction=nonstopmode -halt-on-error main_submission.tex
    bibtex main_submission
    pdflatex -interaction=nonstopmode -halt-on-error main_submission.tex
    pdflatex -interaction=nonstopmode -halt-on-error main_submission.tex
  fi
fi

# tectonic and pdflatex exit 0 even with undefined citations or overfull boxes, so read the log.
LOG="${REPORT_DIR}/main.log"
STATUS=0
LOGS="${LOG}"
[ "${REPORT_PRIVATE:-0}" = "1" ] && LOGS="${LOG} ${REPORT_DIR}/main_submission.log"
if grep -nE "undefined" ${LOGS}; then
  echo "Error: undefined citations or references in ${LOG} (see lines above)." >&2
  STATUS=1
fi
if grep -nE "Overfull" ${LOGS}; then
  echo "Warning: overfull boxes in ${LOG}; a table or line sticks out of its column." >&2
fi

# The report body must be 10-15 pages (references excluded). Only a failure with REPORT_STRICT=1,
# so a half-written draft can still be built; set it for the final build.
if ! (cd "${ROOT_DIR}" && python -c "
import sys
from pathlib import Path
from scripts.check_submission import pdf_pages
ok, msg = pdf_pages(Path('docs/report/main.pdf'))
if ok and Path('docs/report/main_submission.pdf').exists() and '${REPORT_PRIVATE:-0}' == '1':
    ok, msg = pdf_pages(Path('docs/report/main_submission.pdf'))
print(('OK: ' if ok else 'Page check: ') + msg)
sys.exit(0 if ok else 1)
"); then
  if [ "${REPORT_STRICT:-0}" = "1" ]; then
    STATUS=1
  fi
fi
exit "${STATUS}"
