#!/usr/bin/env python3
"""build.py - renders the 911 + unicorn remake: 669 frames, 1080x1920, 60 fps. The same way as the GT-R remake (scripts/gtr_remake/build.py): lossless pieces are kept in PU_WORK/seg, so a fix only renders its own frames again (not in the project folder: iCloud syncs that one, and files being uploaded time out when they are opened).
  build.py [--redo=A-B,C-D] [--jobs=3] [--seconds=100]   renders what is missing and stops in time; run it again until it says "complete"
  build.py --mux                                         picture + sound -> output/porsche_unicorn_remake/<film>.mp4, the silent cut, and <film>_report.json (which clip stands in which frames)"""
import json, os, subprocess, sys, time, numpy as np
from concurrent.futures import ProcessPoolExecutor, as_completed
HERE = os.path.dirname(os.path.abspath(__file__)); R = HERE + "/../../"; OUT = R + "output/porsche_unicorn_remake/"; SEG = os.environ["PU_WORK"].rstrip("/") + "/seg/"; N, STEP, FPS = 669, 12, 60; FILM = "911_unicorn_reel"; sys.path.insert(0, HERE); os.environ.setdefault("PU_THREADS", "2")
def drawn(f):
    """One frame, and the names of the generated clips that were read for it."""
    import film
    if not hasattr(film, "SEEN"):
        film.SEEN = set()
        for n in ("pic", "raw_pic", "soft_edged"):
            g = getattr(film, n); setattr(film, n, (lambda g: lambda c, p: (film.SEEN.add(c), g(c, p))[1])(g))
        g = film.cutout; film.cutout = lambda c, *a: (film.SEEN.add(c), g(c, *a))[1]
    film.SEEN.clear(); x = film.frame(f); u = set(film.SEEN)
    if 267 <= f <= 283: u.add("S08a")
    if 543 <= f <= 565: u.add("S09b")      # the crest and the bonnet are made once and kept
    if 599 <= f <= 611: u.add("S15b2")
    return x, sorted(u)
def piece(a):
    b = min(a + STEP, N); p = f"{SEG}{a:04d}.mkv"; t = time.time(); n = {}
    w = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-qp", "0", "-preset", "ultrafast", "-threads", "2", "-pix_fmt", "yuv444p", p + ".tmp.mkv"], stdin=subprocess.PIPE)
    for f in range(a, b): x, n[f] = drawn(f); assert x.shape == (1920, 1080, 3) and np.isfinite(x).all(), f; w.stdin.write((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8).tobytes())
    w.stdin.close(); assert w.wait() == 0; os.replace(p + ".tmp.mkv", p); json.dump(n, open(f"{SEG}{a:04d}.json", "w")); return a, b, time.time() - t
def report():
    use = {int(f): c for a in range(0, N, STEP) for f, c in json.load(open(f"{SEG}{a:04d}.json")).items()}; out = []; live = {}; assert sorted(use) == list(range(N))
    for f in range(N + 1):
        for c in [c for c in live if f == N or c not in use[f]]: out.append(dict(shot=c, how="ledger", first=live.pop(c), last=f - 1, clip=f"assets/porsche_unicorn_remake/clips/{c}.mp4"))
        for c in () if f == N else use[f]: live.setdefault(c, f)
    return sorted(out, key=lambda s: (s["first"], s["shot"]))
def mux(sound=True):
    ps = [f"{SEG}{a:04d}.mkv" for a in range(0, N, STEP)]; assert all(os.path.exists(p) for p in ps), "pieces missing"; open(SEG + "list.txt", "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in ps)); T = f"{N / FPS:.5f}"
    v = ["-c:v", "libx264", "-profile:v", "high", "-level", "4.2", "-preset", "slow", "-crf", "15", "-maxrate", "40M", "-bufsize", "60M", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-r", str(FPS), "-movflags", "+faststart", "-threads", "6"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", SEG + "list.txt", "-i", OUT + "audio/mix.wav", "-map", "0:v", "-map", "1:a", *v, "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-t", T, OUT + FILM + ".mp4"], check=True)
    json.dump(dict(film=FILM + ".mp4", frames=N, fps=FPS, segments=report()), open(OUT + FILM + "_report.json", "w"), indent=1)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", OUT + FILM + ".mp4", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "96k", "-t", T, "-movflags", "+faststart", OUT + FILM + "_silent_for_use_audio.mp4"], check=True); print("muxed")
if __name__ == "__main__":
    os.makedirs(SEG, exist_ok=True); o = dict(a[2:].split("=") for a in sys.argv[1:] if "=" in a)
    if "--mux" in sys.argv: mux(); sys.exit()
    for r in o.get("redo", "").split(","):
        if r:
            A, B = map(int, r.split("-"))
            for a in range(0, N, STEP):
                if a <= B and a + STEP > A and os.path.exists(f"{SEG}{a:04d}.mkv"): os.remove(f"{SEG}{a:04d}.mkv")
    todo = [a for a in range(0, N, STEP) if not os.path.exists(f"{SEG}{a:04d}.mkv")]; t = time.time(); end = t + float(o.get("seconds", 100)); J = int(o.get("jobs", 3)); print(len(todo), "pieces to do", flush=True); i = 0
    with ProcessPoolExecutor(J) as ex:
        run = {}; todo = todo[::-1]
        while todo or run:
            while todo and len(run) < J and time.time() < end: a = todo.pop(); run[ex.submit(piece, a)] = a
            if not run: break
            for r in as_completed(list(run)): a, b, d = r.result(); del run[r]; i += 1; print(f"{i}: frames {a}-{b - 1} {d:.0f}s  total {time.time() - t:.0f}s", flush=True); break
    left = [a for a in range(0, N, STEP) if not os.path.exists(f"{SEG}{a:04d}.mkv")]; print("complete" if not left else f"{len(left)} pieces left: run again", flush=True); sys.exit(1 if left else 0)
