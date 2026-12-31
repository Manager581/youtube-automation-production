"""Small graded pictures of our own shots for the interface: preview, bin and timeline."""
from night import *
O = A + "ui/th/"; os.makedirs(O, exist_ok=True)
for n in ("N12", "N05", "N06", "N10", "N19", "N22", "N24", "N07", "N21", "N13", "N15"): cv2.imwrite(O + n + ".jpg", (np.clip(cv2.resize(ST(n), (405, 720), interpolation=cv2.INTER_AREA), 0, 1) * 255).astype(np.uint8), [1, 92])
for n in ("D01", "D03", "N01"): cv2.imwrite(O + n + ".jpg", cv2.resize(cv2.imread(A + f"stills/{n}.png"), (540, 960), interpolation=cv2.INTER_AREA), [1, 93])
