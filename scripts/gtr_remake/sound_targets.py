"""Measures the reference mix: loudness every half second and tone balance per section. Writes numbers only (assets/gtr_remake/sound_targets.json).
usage: sound_targets.py REF.wav"""
import sys, json, os, numpy as np, soundfile as sf
from scipy.signal import resample_poly
SEC = [0, 13.40, 16.17, 19.50, 28.933]; BC = [45, 90, 180, 360, 720, 1440, 2880, 5760, 11520]
def rms(x, sr): n = int(.5 * sr); return [round(float(10 * np.log10((x[i:i + n]**2).mean() + 1e-9)), 2) for i in range(0, len(x) - n // 2, n)]
def tone(x, sr, a, b): s = x[int(a * sr):int(b * sr)].mean(1); F = np.abs(np.fft.rfft(s))**2; f = np.fft.rfftfreq(len(s), 1 / sr); return [round(float(10 * np.log10(F[(f >= c / 2**.5) & (f < c * 2**.5)].sum() / F.sum() + 1e-9)), 2) for c in BC]
if __name__ == "__main__":
    x, sr = sf.read(sys.argv[1], always_2d=True); d = dict(rms=rms(x, sr), tone=[tone(x, sr, a, b) for a, b in zip(SEC, SEC[1:])], width=round(float((x[:, 0] - x[:, 1]).std() / (x[:, 0] + x[:, 1]).std()), 3)); json.dump(d, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../assets/gtr_remake/sound_targets.json"), "w")); print(d)
