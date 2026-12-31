#!/bin/bash
# queue.sh REEL_DIR EXPECTED_FRAMES SAMPLES "job args" "job args" ...: one full-res reel at a time, one Blender process per job string
D=$1; N=$2; S=$3; shift 3; L=/tmp/reels_render.lock
until mkdir $L 2>/dev/null; do sleep 4; done; trap 'rmdir $L' EXIT
T=$(date +%s); i=0; for j in "$@"; do i=$((i+1)); nice -n 5 blender --background --python $D/scene.py -- $D/frames 100 $S $j > $D/render_$i.log 2>&1 & done; wait
echo "$(basename $D): $(ls $D/frames | wc -l | tr -d ' ') of $N frames in $(( $(date +%s)-T ))s"; grep -hE "Error|Traceback" $D/render_[0-9].log | head -5
