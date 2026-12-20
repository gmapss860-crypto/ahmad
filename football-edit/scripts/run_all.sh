#!/usr/bin/env bash
# One command: analyse -> plan -> render.   ./scripts/run_all.sh [--preview] [--height 3840] [--hevc]
set -euo pipefail
cd "$(dirname "$0")"
python3 analyze_music.py
python3 probe_footage.py
python3 prep_clips.py
python3 make_shotlist.py
python3 render.py "$@"
echo "Shotlist: ../output/SHOTLIST.md"
