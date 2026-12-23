#!/bin/bash
# Reproduce all results from the stored snapshot (no network needed).
set -e
cd "$(dirname "$0")"
for step in 02_merge 03_screen 03b_snowball 04_agreement 05_summarize 06_make_latex 07_make_workbook; do
  echo "== $step"
  python3 "scripts/$step.py"
done
