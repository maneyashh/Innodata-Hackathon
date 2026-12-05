#!/bin/bash
# Runs the validation matrix (nop and oracle) for every task in tasks/.
# Each invocation writes to a fresh folder jobs/validation-<timestamp>/ so
# re-runs never collide with earlier results. The committed reference run
# is in jobs/final/.
export PYTHONIOENCODING=utf-8 PYTHONUTF8=1
OUT="jobs/validation-$(date +%Y%m%d-%H%M%S)"
mkdir -p "$OUT"
for t in tasks/*/; do
  n=$(basename "$t")
  for a in nop oracle; do
    harbor run -p "$t" -a "$a" -k 1 --job-name "val-$a-$n" -o "$OUT" --no-delete -y -q > "$OUT/val-$a-$n.log" 2>&1
  done
done
echo "done: see $OUT/"
