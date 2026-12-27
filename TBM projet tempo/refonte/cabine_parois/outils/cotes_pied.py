import sys, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/cabine_parois/outils"); import sans_blender
import pieces_fus_cabine_parois as M, pieces_fus_vitrage as VI
for a in (-150, -160, -172, -184, -194, -198.35, -207, -215, -225, -232, -238): print("a %.1f y_tab %.2f" % (a, float(M.y_tab(np.array([a]))[0])), end=" ; ")
print()
for h in ("F1", "F2", "R1", "R3", "R4"):
    k, _, R = VI._bords(h)[:3]; P = k.point(R, M.D0 * np.ones(len(R))); i = P[:, 1].argmin(); print(h, "bas de l'embrasure y %.2f a %.1f ; tablette y %.2f" % (P[i, 1], P[i, 2], float(M.y_tab(P[i, 2:])[0])))
