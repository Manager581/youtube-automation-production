"""Measures the reference mix: loudness every half second, tone balance per section, and loudness every 100 ms in five pitch ranges. Writes numbers only (assets/gtr_remake/sound_targets.json).
usage: sound_targets.py REF.wav"""
import sys, json, os, numpy as np, soundfile as sf
from scipy.signal import resample_poly
SEC = [0, 13.40, 16.17, 19.50, 28.933]; BC = [45, 90, 180, 360, 720, 1440, 2880, 5760, 11520]
def rms(x, sr): n = int(.5 * sr); return [round(float(10 * np.log10((x[i:i + n]**2).mean() + 1e-9)), 2) for i in range(0, len(x) - n // 2, n)]
def tone(x, sr, a, b): s = x[int(a * sr):int(b * sr)].mean(1); F = np.abs(np.fft.rfft(s))**2; f = np.fft.rfftfreq(len(s), 1 / sr); return [round(float(10 * np.log10(F[(f >= c / 2**.5) & (f < c * 2**.5)].sum() / F.sum() + 1e-9)), 2) for c in BC]
FINE = [(50, 250), (250, 1000), (1000, 4000), (4000, 9000), (9000, 16000)]
def fine(x, sr):
    """dB in five pitch ranges (rows), every 100 ms (columns); x must be 48 kHz"""
    from scipy.signal import stft
    assert sr == 48000; f, t, Z = stft(x.mean(1), sr, nperseg=4096, noverlap=4096 - 1200, scaling="psd"); P = np.abs(Z)**2; L = np.array([P[(f >= a) & (f < b)].sum(0) for a, b in FINE]); n = L.shape[1] // 4 * 4; return 10 * np.log10(L[:, :n].reshape(len(FINE), -1, 4).mean(2) + 1e-14)
if __name__ == "__main__":
    x, sr = sf.read(sys.argv[1], always_2d=True); d = dict(rms=rms(x, sr), tone=[tone(x, sr, a, b) for a, b in zip(SEC, SEC[1:])], width=round(float((x[:, 0] - x[:, 1]).std() / (x[:, 0] + x[:, 1]).std()), 3), fine=[[round(float(v), 1) for v in r] for r in fine(x if sr == 48000 else resample_poly(x, 160, 147, axis=0), 48000)]); json.dump(d, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../assets/gtr_remake/sound_targets.json"), "w")); print({k: v for k, v in d.items() if k != "fine"}, "fine", len(d["fine"]), "x", len(d["fine"][0]))
