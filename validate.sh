#!/bin/bash
export PYTHONIOENCODING=utf-8 PYTHONUTF8=1
for t in tasks/*/; do
  n=$(basename $t)
  for a in oracle nop; do
    harbor run -p "$t" -a $a --job-name "val-$a-$n" -o jobs -q > "val-$a-$n.log" 2>&1
  done
done
echo DONE > validate.done
