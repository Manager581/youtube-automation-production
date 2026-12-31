#!/bin/bash
# real size of the code this reel is made from, and the video size to encode to (exactly 800x)
D=$(cd "$(dirname "$0")" && pwd); C=$(cat $D/../kit/{bl,captions,snd,assemble}.py $D/{scene,cues,audio,plate}.py | wc -c | tr -d ' ')
printf '{"code_bytes": %d, "target": %d, "code": "%d KB", "video": "%d MB"}' $C $((C*800)) $(((C+500)/1000)) $(((C*800+500000)/1000000)) > $D/numbers.json
echo "--size $((C*800))"
