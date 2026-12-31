#!/bin/bash
L=/tmp/reels_render.lock; D=$(cd "$(dirname "$0")" && pwd)
until mkdir $L 2>/dev/null; do sleep .2; done; trap 'rmdir $L' EXIT
blender --background --python $D/scene.py -- $D/frames 50 4 bench 2>&1 | grep -E "BENCH|EXTRA|Error|Traceback|busy|line "
