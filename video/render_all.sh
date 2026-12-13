#!/bin/bash
# Render the six videos in three parallel batches, then build the player page.
cd "$(dirname "$0")/.."
PY=/Users/macbookantoine/.cache/explainer-video/venv/bin/python
run() { $PY tools/render_videos.py video/spec.json "$PWD/videos/_r$1" --no-player --only $2 $3 > video/render_$1.log 2>&1; }
run 1 01 02 & run 2 03 04 & run 3 05 06 & wait
mv videos/_r*/*.mp4 videos/ && rm -rf videos/_r*
$PY tools/make_player.py
