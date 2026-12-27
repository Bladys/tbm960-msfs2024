import sys; sys.path[:0] = ["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile", "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"]
sys.dont_write_bytecode = True
import numpy as np, math, cotes_aile as G
from cotes_aile import y_haut, y_bas
np.set_printoptions(precision=3, suppress=True, linewidth=200)
for x in (201.0, 220.0, 238.5):
    S = G.section_aileron(x, 17, 2); O = G.axe_aileron(x); L = float(G.AILERON_H(x)); B0 = float(G.AILERON_B0(x)); B1 = float(G.AILERON_B1(x)); yh = float(y_haut(x, L)); print("x", x, "axe a %.3f y %.3f" % (O[2], O[1]), "levre a %.3f y %.3f  dessous levre rayon %.3f ; B0 %.3f B1 %.3f" % (L, yh, math.hypot(L - O[2], yh - G.EP_LEVRE - O[1]), B0, B1), "R nez", math.hypot(L - O[2], yh - G.EP_LEVRE * .7 - O[1]) - G.mm(2.5))
    for i, (a, y) in enumerate(S): r = math.hypot(a - O[2], y - O[1]); print(i, "a-levre %.3f  sous extrados %.3f  sur intrados %.3f  rayon %.3f angle %.1f" % (a - L, float(y_haut(x, a)) - y, y - float(y_bas(x, a)), r, math.degrees(math.atan2(y - O[1], a - O[2]))))
