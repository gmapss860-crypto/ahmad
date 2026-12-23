#!/bin/sh
# render.sh SCALE NAME : 4 workers, joined and muxed with the mix
PY=$HOME/.venvs/cut/bin/python; R=${WORK:-work/v8}/r; mkdir -p $R output
for p in 0 1 2 3; do $PY scripts/v14/edit14.py $R/$2 $1 60 $p 4 & done; wait
for p in 0 1 2 3; do echo "file '$2_$p.mp4'"; done > $R/$2.txt
echo RENDER DONE
