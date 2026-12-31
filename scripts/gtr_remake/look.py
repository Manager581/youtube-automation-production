#!/usr/bin/env python3
"""look.py - the GT-R remake grade. Pulls the generated violet-black night towards the reference's steel blue, without draining the Bayside Blue.
  look.py IN.png OUT.png            grade one image to check it by eye"""
import sys, numpy as np, cv2
def grade(img, violet=0.75, sat=0.92, black=0.0, gain=1.0):
    """img: float32 BGR 0..1. violet: how much of the magenta bias to remove from low-saturation (fog, ice, sky) pixels."""
    lab = cv2.cvtColor(img.astype(np.float32), cv2.COLOR_BGR2LAB); L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    chroma = np.sqrt(a*a + b*b); paint = np.clip((chroma - 34) / 26, 0, 1)            # strong blue paint and red lamps keep their colour
    k = violet * (1 - paint*0.8); cold = np.clip(-b / 8, 0, 1)                         # only cold pixels are shifted, warm steel and skin are left alone
    a2 = a * (1 - k*cold) - 2.2*k*cold*np.clip(L/60, 0, 1); b2 = b * (1 - 0.18*k*cold)
    out = cv2.cvtColor(np.dstack([L, a2*sat, b2*sat]).astype(np.float32), cv2.COLOR_LAB2BGR)
    return np.clip((out - black) / (1 - black) * gain, 0, 1)
if __name__ == "__main__":
    i = cv2.imread(sys.argv[1]).astype(np.float32) / 255; cv2.imwrite(sys.argv[2], (grade(i) * 255 + .5).astype(np.uint8))
