import numpy as np
from PIL import Image
R = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/"
pos = np.load(R + "travail_m/capot_position.npy")[::-1]; x, s, y = pos[..., 0], pos[..., 1] - 3.85, pos[..., 2]
print("ilot 1, colonne 1660 : ligne, s, y, x"); print("  ".join("%d:%.2f/%.2f/%.2f" % (r, s[r, 1660], y[r, 1660], x[r, 1660]) for r in range(14, 40)))
print("ilot 1, colonne 1690"); print("  ".join("%d:%.2f/%.2f/%.2f" % (r, s[r, 1690], y[r, 1690], x[r, 1690]) for r in range(14, 40)))
print("ilot 11, ligne 3920"); print("  ".join("%d:%.3f/%.2f/%.2f" % (c, s[3920, c], y[3920, c], x[3920, c]) for c in range(2076, 2104)))
print("ilot 11, ligne 3960"); print("  ".join("%d:%.3f/%.2f/%.2f" % (c, s[3960, c], y[3960, c], x[3960, c]) for c in range(2076, 2104)))
# textes au triangle gris, cote droit
print("triangle : lignes 764-782, colonnes 2890-2912 (s/y)")
for r in range(764, 783, 2): print(r, " ".join("%.1f/%.1f/%.1f" % (x[r, c], s[r, c], y[r, c]) for c in range(2888, 2914, 2)))
