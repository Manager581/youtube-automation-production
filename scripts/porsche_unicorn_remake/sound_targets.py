"""sound_targets.py STEMS_DIR : measures the original's sound. Numbers only go into assets/porsche_unicorn_remake/sound_targets.json; the sound itself stays in the git-ignored research folder.
STEMS_DIR = its four layers, made with: python -m demucs -n htdemucs_ft -o OUT ref.wav   (drums.wav, bass.wav, other.wav, vocals.wav)
Keeps: loudness and tone of the finished original, and for every layer how loud (over time), how bright and how wide it is. Same measuring code as the GT-R remake (scripts/gtr_remake/sound.py, sound_targets.py)."""
import json, os, subprocess, sys, numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = HERE + "/../../"; sys.path[:0] = [HERE, ROOT + "scripts/gtr_remake"]
import score as s; g = s.g
REF = ROOT + "research/porsche_unicorn_remake/ref_DhLokgRRUFO/ref_0.mp4"
def load(p): r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vn", "-ac", "2", "-ar", str(g.SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout; x = np.frombuffer(r, np.float32).reshape(-1, 2).astype(np.float64); return np.pad(x, ((0, max(0, g.N - len(x))), (0, 0)))[:g.N]
r1 = lambda a, k=1: [round(float(v), k) for v in a]
if __name__ == "__main__":
    x = load(REF); D = sys.argv[1].rstrip("/") + "/"; T = dict(about="numbers measured on the original reel's sound; no sound of it is stored here", loud=g.lufs(REF), rms=g.rms(x, g.SR), tone=[g.tone(x, g.SR, a, b) for a, b in zip(g.SEC, g.SEC[1:])], fine=[r1(r) for r in g.fine(x, g.SR)], layers={})
    for k, n, h, w in (("hits", "drums", .25, .5), ("bass", "bass", .01, .03), ("chords", "other", .01, .03), ("voice", "vocals", .25, .5)):
        y = load(D + n + ".wav"); T["layers"][k] = dict(step=h, window=w, loudness=r1(g.loudness(y, g.SR, h, w)), tone=[r1(g.bands(y, g.SR, a, b)) for a, b in zip(g.PARTS, g.PARTS[1:])], width=r1(g.width(y, g.SR), 3))
    y = g.flt(x, 28, 75); T["deep"] = dict(step=.01, window=.05, loudness=r1(g.loudness(y, g.SR, .01, .05)))
    json.dump(T, open(s.A + "sound_targets.json", "w")); print(T["loud"]); print("dB per half second", T["rms"]); print({k: v["width"] for k, v in T["layers"].items()})
    for k, v in {**T["layers"], "deep": T["deep"]}.items(): q = np.array(v["loudness"]); t = np.arange(len(q)) * v["step"]; print(f"{k:7s} intro {10 * np.log10(np.mean(10 ** (q[t < s.DROP] / 10))):6.1f} dB   after the drop {10 * np.log10(np.mean(10 ** (q[t >= s.DROP] / 10))):6.1f} dB")
