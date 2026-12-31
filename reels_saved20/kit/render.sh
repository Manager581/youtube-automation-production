#!/bin/bash
# render.sh REEL_DIR LAST_FRAME: waits its turn (one full-res render at a time), then renders in 3 even shards of interleaved ranges
D=$1; N=$2; L=/tmp/reels_render.lock
sleep 5; while pgrep -f "01_speedboat/scene.py|04_boatgame/(scene.py|render.sh)" >/dev/null || ! mkdir $L 2>/dev/null; do sleep 4; done; trap 'rmdir $L' EXIT
T=$(date +%s); a=$(( (N+1)/3 )); b=$(( 2*(N+1)/3 )); for r in 0-$((a-1)) $a-$((b-1)) $b-$N; do nice -n 5 blender --background --python $D/scene.py -- $D/frames 100 ${3:-24} $r > $D/render_$r.log 2>&1 & done; wait
echo "$(basename $D) render took $(( $(date +%s)-T ))s, frames $(ls $D/frames | wc -l) of $((N+1))"; grep -hE "Error|Traceback" $D/render_*.log | head -5
