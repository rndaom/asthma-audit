#!/bin/bash
set -e
ulimit -c 0
export OMP_THREAD_LIMIT=1
for p in 2 3 4 5 6; do
  pdftoppm -f "$p" -l "$p" -scale-to 1500 -gray -singlefile scratch/2006-005677-22-10088 | tesseract stdin stdout 2>/dev/null > "scratch/ocr$p"
done
for p in 7 8 9 10 11 12; do
  pdftoppm -f "$p" -l "$p" -scale-to 1500 -gray -singlefile scratch/2004-000825-31-16016 | tesseract stdin stdout 2>/dev/null > "scratch/cic$p"
done
