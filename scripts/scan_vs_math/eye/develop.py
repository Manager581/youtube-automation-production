"""From the renderer's linear light to the picture: exposure, contrast and a soft shoulder, like developing a photo."""
import numpy as np
from PIL import Image
STOPS = 2                                                       # frames are stored this many stops down so that glints are not clipped
def lin(v): return np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)
def srgb(v): v = np.clip(v, 0, 1); return np.where(v <= .0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - .055)
def load(path):                                                 # 16-bit PNG
    import subprocess; w, h = Image.open(path).size; b = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb48le", "-"], capture_output=True).stdout
    return lin(np.frombuffer(b, "<u2").reshape(h, w, 3).astype(np.float32) / 65535) * 2 ** STOPS
GAIN, GAMMA = np.array([1.45, 1.45, 1.52], np.float32), 1.34
def develop(x, k=1.):
    y = GAIN * k * np.maximum(x, 0) ** GAMMA; y = y / (1 + (y / 1.04) ** 3) ** (1 / 3); return srgb(y).astype(np.float32)
