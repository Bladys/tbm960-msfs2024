import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
R = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/"
pos = np.load(R + "travail_m/capot_position.npy")[::-1]; print(pos.shape, pos.dtype)
C = np.asarray(Image.open(R + "revue/projet/texture/TBM960_CAPOT_COMP.png").convert("RGB")); A = np.asarray(Image.open(R + "revue/projet/texture/TBM960_CAPOT_ALBD.png").convert("RGB")); N = np.asarray(Image.open(R + "revue/projet/texture/TBM960_CAPOT_NORM.png").convert("RGB"))
print(C.shape, A.shape, N.shape)
for i in range(3):
    v = pos[..., i][pos[..., i] > -99]; print("axe", i, v.min(), v.max())
np.save("dummy.npy", np.zeros(1))
