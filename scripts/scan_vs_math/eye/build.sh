#!/bin/zsh
# The eye reel from nothing: scripts/scan_vs_math/eye/build.sh [OUT.mp4]
# Needs Blender 5 (Apple graphics chip), ffmpeg, the venv and GarageBand's sound library. About an hour, 45 minutes of it the pictures; anything already in the work folder is kept.
# To change the eye: edit eye.py, then delete WORK/eye/pictures and WORK/eye/window.mkv.
set -e; cd "${0:a:h}/../../.."; export SVM_TMP="${SVM_TMP:-$PWD/output/scan_vs_math/work}"; W=$SVM_TMP/eye; S=scripts/scan_vs_math; R="venv/bin/python $S/eye/reel.py"; OUT=${1:-output/scan_vs_math_eye/scan_vs_math_eye_v1.mp4}; mkdir -p $W/pictures $W/snd $SVM_TMP/mt ${OUT:h}
P=$W/eye_contact.jpg; [ -f $P ] || curl -sfo $P "https://upload.wikimedia.org/wikipedia/commons/4/4e/Eye_Contact_%28Unsplash%29.jpg"      # "Eye Contact" by Jordan Whitfield, CC0
[ "$(shasum $P | cut -d' ' -f1)" = 37565a71723ff63f280b0afd2b571de9b52bd130 ] || { echo "not the photo this reel was made from"; exit 1; }
[ -f $SVM_TMP/mt/PlexMono-Bold.ttf ] || venv/bin/python - $SVM_TMP/mt <<'F'
import glob, sys; from fontTools.ttLib import TTFont            # IBM Plex Mono (Open Font License), from the copy gradio ships
for w in ("Regular", "Bold"): f = TTFont(glob.glob(f"venv/lib/python3*/site-packages/gradio/templates/frontend/static/fonts/IBMPlexMono/IBMPlexMono-{w}.woff2")[0]); f.flavor = None; f.save(f"{sys.argv[1]}/PlexMono-{w}.ttf")
F
${=R} plan $W/plan.json
if [ ! -f $W/window.mkv ]; then
  /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P $S/eye/shoot.py -- film $W/plan.json $W/pictures | grep -E "^SHOT|rror"
  ${=R} win $W/plan.json $W/pictures $P $W/window.mkv
fi
[ -f $W/snd/mix.wav ] || ${=R} score $W/snd
${=R} comp $W/window.mkv $OUT --audio $W/snd/mix.wav --crf 15
echo "built $OUT; now: venv/bin/python run_gates.py all assets/scan_vs_math_eye/lane.json --render $OUT"
