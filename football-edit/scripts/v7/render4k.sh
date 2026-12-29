#!/bin/sh
# full 2160x3840 render, 4 workers
PY=$HOME/.venvs/cut/bin/python
$PY scripts/v7/edit.py cards 2
rm -rf work/v7/fx/*_3840
for s in orbit glass ui dgoal dduel; do for p in 0 1 2 3; do node scripts/v7/shoot.mjs 2 60 $p 4 $s & done; wait; done
for p in 0 1 2 3; do $PY scripts/v7/edit.py work/v7/r/k4 2 60 $p 4 & done; wait
for p in 0 1 2 3; do echo "file 'k4_$p.mp4'"; done > work/v7/r/k4.txt
echo RENDER DONE
