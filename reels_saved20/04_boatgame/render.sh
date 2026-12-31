#!/bin/bash
# waits for reel 01's Blender jobs so the two renders never compete for the GPU
while pgrep -f 01_speedboat/scene.py >/dev/null; do sleep 3; done
T=$(date +%s); r() { n=$1; shift; nice -n 5 blender --background --python /Users/jefflawrence/Documents/youtube-automation-production/reels_saved20/04_boatgame/scene.py -- /Users/jefflawrence/Documents/youtube-automation-production/reels_saved20/04_boatgame/frames 100 24 "$@" > /Users/jefflawrence/Documents/youtube-automation-production/reels_saved20/04_boatgame/render_$n.log 2>&1 & }
r a 7:0-75 7:615-780; r b 7:781-899 5:465-552 6:540-627; r c 0:75-177 0:720-810 1:165-252 2:240-327 3:315-402 4:390-477; wait
echo "render took $(( $(date +%s)-T ))s, frames $(ls /Users/jefflawrence/Documents/youtube-automation-production/reels_saved20/04_boatgame/frames | wc -l)"; grep -hE "Error|Traceback" /Users/jefflawrence/Documents/youtube-automation-production/reels_saved20/04_boatgame/render_*.log | head
