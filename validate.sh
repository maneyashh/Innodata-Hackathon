#!/bin/bash
# Runs the guideline validation matrix (nop and oracle) for every task in tasks/.
# Results go to jobs/final/ (one folder per run).
export PYTHONIOENCODING=utf-8 PYTHONUTF8=1
for t in tasks/*/; do
  n=$(basename "$t")
  for a in nop oracle; do
    harbor run -p "$t" -a "$a" -k 1 --job-name "val-$a-$n" -o jobs/final --no-delete -y -q > "jobs/final/val-$a-$n.log" 2>&1
  done
done
echo "done: see jobs/final/"
