import numpy as np
from PIL import Image
from scipy import ndimage as ND
Image.MAX_IMAGE_PIXELS = None
R = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/"; O = R + "revue/travail_nez/"
pos = np.load(R + "travail_m/capot_position.npy")[::-1]; x, s, y = pos[..., 0], pos[..., 1] - 3.85, pos[..., 2]
A = np.asarray(Image.open(R + "revue/projet/texture/TBM960_CAPOT_ALBD.png").convert("RGB"))
print("s min peau", np.percentile(s[s > -90], [0, .1, 1, 5]))
m = (x > 8) & (s < 1.6) & (s > -90) & (y > -3) & (y < 5); L, n = ND.label(ND.binary_dilation(m, iterations=2)); print("ilots", n)
for k, q in enumerate(ND.find_objects(L)):
    M = (L[q] == k + 1) & m[q]
    if M.sum() < 60: continue
    r, c = q; print(k + 1, "lignes", r.start, r.stop, "colonnes", c.start, c.stop, "n", M.sum(), "s %.2f..%.2f y %.2f..%.2f x %.2f..%.2f" % (s[q][M].min(), s[q][M].max(), y[q][M].min(), y[q][M].max(), x[q][M].min(), x[q][M].max()))
    if M.sum() > 2000: Image.fromarray(A[max(r.start - 10, 0):r.stop + 10, max(c.start - 10, 0):c.stop + 10]).resize(((c.stop - c.start + 20) * 4, (r.stop - r.start + 20) * 4), 0).save(O + "bord_%d.png" % (k + 1))
