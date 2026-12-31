"""Renders the cut: 868 frames, 1080x1920, 30 fps. Lossless pieces of 14 frames are cached, so a fix only re-renders its own frames.
usage: build.py [--redo=A-B,C-D] [--jobs=5]      then  build.py --mux"""
import sys, os, subprocess, importlib, time
import numpy as np
from concurrent.futures import ProcessPoolExecutor, as_completed
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, "../../"); sys.path.insert(0, HERE); SEG = R + "output/gtr_remake/seg/"; OUT = R + "output/gtr_remake/"; N, STEP = 868, 14
def piece(a):
    b = min(a + STEP, N); p = f"{SEG}{a:04d}.mkv"; t = time.time(); w = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", "30", "-i", "-", "-c:v", "libx264", "-qp", "0", "-preset", "ultrafast", "-threads", "2", "-pix_fmt", "yuv444p", p + ".tmp.mkv"], stdin=subprocess.PIPE)
    for f in range(a, b): x = importlib.import_module("night" if f >= 485 else "day").render(f); assert x.shape == (1920, 1080, 3) and np.isfinite(x).all(), f; w.stdin.write((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8).tobytes())
    w.stdin.close(); assert w.wait() == 0; os.replace(p + ".tmp.mkv", p); return a, b, time.time() - t
def mux():
    ps = [f"{SEG}{a:04d}.mkv" for a in range(0, N, STEP)]; assert all(os.path.exists(p) for p in ps), "pieces missing"; open(SEG + "list.txt", "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in ps)); aud = OUT + "audio/mix.wav"
    v = ["-c:v", "libx264", "-profile:v", "high", "-level", "4.2", "-preset", "slow", "-crf", "14", "-maxrate", "28M", "-bufsize", "40M", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-r", "30", "-movflags", "+faststart", "-threads", "6"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", SEG + "list.txt", "-i", aud, "-map", "0:v", "-map", "1:a", *v, "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-t", str(N / 30), OUT + "R34_reel_rebuilt_sound.mp4"], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", OUT + "R34_reel_rebuilt_sound.mp4", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "96k", "-t", str(N / 30), "-movflags", "+faststart", OUT + "R34_reel_silent_for_use_audio.mp4"], check=True); print("muxed")
if __name__ == "__main__":
    os.makedirs(SEG, exist_ok=True); o = dict(a[2:].split("=") for a in sys.argv[1:] if "=" in a)
    if "--mux" in sys.argv: mux(); sys.exit()
    todo = [a for a in range(0, N, STEP) if not os.path.exists(f"{SEG}{a:04d}.mkv") or any(a < int(r.split("-")[1]) + 1 and a + STEP > int(r.split("-")[0]) for r in o.get("redo", "").split(",") if r)]; t = time.time(); print(len(todo), "pieces", flush=True)
    with ProcessPoolExecutor(int(o.get("jobs", 5))) as ex:
        for i, r in enumerate(as_completed([ex.submit(piece, a) for a in todo])): a, b, d = r.result(); print(f"{i + 1}/{len(todo)} frames {a}-{b - 1} {d:.0f}s  total {time.time() - t:.0f}s", flush=True)
    print("done", flush=True)
