#!/bin/bash
# finish.sh "reel:expected_frames" ...: as each full render lands, add captions and sound and write <reel>/assemble.log (one at a time)
K=$(cd "$(dirname "$0")" && pwd); B=$(dirname $K); R=$(dirname $B); left=("$@")
while [ ${#left[@]} -gt 0 ]; do
  next=()
  for x in "${left[@]}"; do
    r=${x%%:*}; n=${x##*:}; D=$B/$r
    # done = every frame is there, no Blender is still on this reel
    if [ "$(ls $D/frames 2>/dev/null | wc -l)" -ge "$n" ] && ! pgrep -f "MacOS/Blender.*$r/scene.py" >/dev/null; then sleep 2
      extra=(); [ -f $D/pre.sh ] && extra=($(bash $D/pre.sh))
      nice -n 8 $R/venv/bin/python $K/assemble.py $D $D/$r.mp4 "${extra[@]}" > $D/assemble.log 2>&1; echo "$r: $(tail -3 $D/assemble.log | tr '\n' ' ' | cut -c1-420)"
    else next+=("$x"); fi
  done; left=("${next[@]}"); [ ${#left[@]} -gt 0 ] && sleep 6
done
exit 0
