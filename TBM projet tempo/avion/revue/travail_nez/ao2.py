import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
R = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/"
pos = np.load(R + "travail_m/capot_position.npy")[::-1]; x, s, y = pos[..., 0], pos[..., 1] - 3.85, pos[..., 2]
C = np.asarray(Image.open(R + "revue/projet/texture/TBM960_CAPOT_COMP.png").convert("RGB")); A = np.asarray(Image.open(R + "revue/projet/texture/TBM960_CAPOT_ALBD.png").convert("RGB")); W = np.asarray(Image.open(R + "revue/projet/texture.BLANC_NEUTRE/TBM960_CAPOT_ALBD.png").convert("RGB")) if __import__("os").path.exists(R + "revue/projet/texture.BLANC_NEUTRE/TBM960_CAPOT_ALBD.png") else A
for c in (1, -1):
    for s0 in (24., 40., 50., 60., 68.):
        m = (np.abs(s - s0) < .025) & (x * c > 5) & (y > -17.5) & (y < -11.5); I = np.argwhere(m); o = np.argsort(y[m]); I = I[o]; yy = y[m][o]; v = C[I[:, 0], I[:, 1]]; w = W[I[:, 0], I[:, 1]].astype(int).mean(1); a = A[I[:, 0], I[:, 1]].astype(int).mean(1)
        b = np.arange(-17.4, -11.6, .2); k = np.digitize(yy, b)
        print("cote", c, "s", s0, "n", len(yy)); print("   " + " ".join("%.1f:%d/%d/%d" % (b[j] , v[k == j + 1, 0].min(), v[k == j + 1, 1].mean(), w[k == j + 1].min()) for j in range(len(b)) if (k == j + 1).any()))
