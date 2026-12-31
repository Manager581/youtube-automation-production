#!/bin/bash
# sheet.sh DIR OUT COLS WIDTH: contact sheet of f_*.png (or L*_*.png) in DIR
D=$1; montage -version >/dev/null 2>&1 && exec montage $D/[fL]*_????.png -tile ${3}x -geometry ${4}x+4+4 -background '#222' $2
exec "$(dirname $0)/../../venv/bin/python" - "$@" <<'P'
import sys, glob; from PIL import Image
D, O, c, w = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); fs = sorted(glob.glob(D+"/[fL]*_????.png")); h = w*16//9; s = Image.new("RGB", (c*(w+4), -(-len(fs)//c)*(h+4)))
[s.paste(Image.open(f).convert("RGB").resize((w,h)), ((i%c)*(w+4), (i//c)*(h+4))) for i, f in enumerate(fs)]; s.save(O)
P
