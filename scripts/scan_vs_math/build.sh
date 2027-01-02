#!/bin/zsh
# The whole reel from nothing: scripts/scan_vs_math/build.sh [OUT.mp4]
# Needs swiftc, ffmpeg, the venv and GarageBand's sound library (/Library/Application Support/Logic). About 10 minutes, 8 of them the take; anything already in the work folder is kept.
# street.metal is committed; to change the street edit street.template.metal, run fit_street.py WORK/scan, and delete WORK/mt/window.mkv.
set -e; cd "${0:a:h}/../.."; export SVM_TMP="${SVM_TMP:-$PWD/output/scan_vs_math/work}"; W=$SVM_TMP; S=scripts/scan_vs_math; OUT=${1:-output/scan_vs_math/scan_vs_math_v1.mp4}; mkdir -p $W/scan $W/maps $W/mt $W/snd
N=cobblestone_floor_08; get() { [ -f $W/scan/$2 ] || curl -sfo $W/scan/$2 https://dl.polyhaven.org/file/ph-assets/Textures/$1/4k/$N/$2; [ "$(md5 -q $W/scan/$2)" = $3 ] || { echo "$2 is not the file this reel was made from"; exit 1; } }      # Poly Haven, CC0, by Rob Tuytel
get jpg ${N}_diff_4k.jpg af2a0e9b91b4f544c4eab44a8bc1c354; get png ${N}_disp_4k.png cf432ba118d2d31c1890aef0e674f0b3; get jpg ${N}_nor_gl_4k.jpg 149e98bdaa640bb26f271f4725635a52; get jpg ${N}_rough_4k.jpg 31887840b3019064c4c4ca73d36006c9
[ -f $W/maps/n5.bin ] || venv/bin/python $S/scan_maps.py $W/scan $W/maps
[ $W/mt/render -nt $S/render.swift ] || swiftc -O $S/render.swift -o $W/mt/render
[ -f $W/mt/PlexMono-Bold.ttf ] || venv/bin/python - $W/mt <<'P'
import glob, sys; from fontTools.ttLib import TTFont            # IBM Plex Mono (Open Font License), from the copy gradio ships
for w in ("Regular", "Bold"): f = TTFont(glob.glob(f"venv/lib/python3*/site-packages/gradio/templates/frontend/static/fonts/IBMPlexMono/IBMPlexMono-{w}.woff2")[0]); f.flavor = None; f.save(f"{sys.argv[1]}/PlexMono-{w}.ttf")
P
[ -f $W/mt/window.mkv ] || venv/bin/python $S/film.py trace $W/mt/window.mkv --spp 128 --maps 4096
[ -f $W/snd/mix.wav ] || venv/bin/python $S/score.py $W/snd
venv/bin/python $S/film.py comp $W/mt/window.mkv $OUT --audio $W/snd/mix.wav --crf 15
echo "built $OUT; now: venv/bin/python run_gates.py all assets/scan_vs_math/lane.json --render $OUT"
