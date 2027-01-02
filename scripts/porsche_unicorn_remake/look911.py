"""look911.py - one look for all clips. The curves come from measure/light.py: lightness and colour cast of the original's calm frames next to ours. We go about half the way, so the paint stays deep black."""
import functools, os, sys, numpy as np, cv2
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)) + "/../gtr_remake"]
from scipy.interpolate import PchipInterpolator
#            our lightness -> wanted lightness                                                       blue-yellow shift of dark, middle, bright   strength of warm / other colours
SET = dict(wood=(((0, 3.), (2.8, 6.4), (9.6, 13.2), (21.3, 25.6), (39, 40.4), (54.2, 55.4), (77.6, 75.), (100, 97)), (.5, 2.6, 3.6), 1.26, 1.05),
           road=(((0, 1.6), (4.9, 7.4), (16.5, 18.9), (37.2, 36.2), (52.5, 48.6), (64, 61.0), (82.4, 79.), (100, 97)), (-.4, 1.4, 2.4), 1.16, 1.03),
           yard=(((0, 1.8), (4.6, 6.2), (14.2, 15.), (33.9, 32.6), (59.3, 53.), (69.7, 63.4), (81.1, 78.8), (100, 97)), (-.2, 2.2, 3.0), 1.08, 1.03))
@functools.lru_cache(None)
def curve(g): p = np.array(SET[g][0], float); x = np.linspace(0, 100, 1025); b = np.array(SET[g][1]); return PchipInterpolator(p[:, 0], p[:, 1])(x).astype(np.float32), np.interp(x, [8, 32, 62], b).astype(np.float32)
def grade(x, g, f=0):
    l = cv2.cvtColor(np.clip(x, 0, 1).astype(np.float32), cv2.COLOR_BGR2LAB); c, s = curve(g); i = np.clip(l[..., 0] * 10.24, 0, 1024).astype(np.int32); a, b = l[..., 1], l[..., 2]; warm = np.clip((b - 4) / 14, 0, 1) * np.clip(1.6 - np.abs(a) / 26, 0, 1); k = SET[g][3] + (SET[g][2] - SET[g][3]) * warm; k = k * (1 - .42 * np.clip((-b - 2) / 12, 0, 1))      # black paint mirrors a blue sky: a little less blue, so that the car stays black
    l[..., 2] = b * k + s[i]; l[..., 1] = a * k; l[..., 0] = c[i]; return np.clip(cv2.cvtColor(l, cv2.COLOR_LAB2BGR), 0, 1)
def expose(x, ev):
    """Exposure in stops, in linear light like a camera's: dark paint stays far below the ground and the sky, whites run out softly and lose their colour."""
    if abs(ev) < .01: return x
    g = 2.**ev; y = np.clip(x, 0, 1).astype(np.float32)**2.2 * np.float32(g)
    if g > 1:
        t = .45; m = y.max(2, keepdims=True); u = np.clip((m - t) / (g - t), 0, 1); n = np.where(m > t, t + (1 - t) * (1 - (1 - u)**((g - t) / (1 - t))), m); y = y * (n / np.maximum(m, 1e-6)); w = np.clip((m - .9) / 1.3, 0, 1) * .75; y = y + (n - y) * w
    return np.clip(y, 0, 1)**(1 / 2.2)
def finish(x, f, sh=1., sc=1.):
    h, w = x.shape[:2]
    if sh < 1.7: k = .42 * (1.7 - sh) / .7; x = x + k * (x - cv2.GaussianBlur(x, (0, 0), 1.25 * sc))      # only where the picture rests
    v = vig(w, h); x = np.clip(x, 0, 1) * v
    if sc == 1: from fx import grain; x = grain(x, .0105, 9000 + f)
    return np.clip(x, 0, 1)
@functools.lru_cache(None)
def vig(w, h): y, x = np.mgrid[0:h, 0:w].astype(np.float32); return np.clip(1 - .20 * (((x / w - .5) / .72)**2 + ((y / h - .5) / .74)**2)**1.3, 0, 1)[..., None]
