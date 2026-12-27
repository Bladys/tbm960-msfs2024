# ecart des facettes de l'aileron et du compensateur a la peau theorique ; jour du compensateur ; profondeur du fut de charniere (Blender : lit le module lui-meme)
import sys; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun", r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import numpy as np, pieces_aile_gauchissement as M, cotes_aile as G
from mathutils.bvhtree import BVHTree
np.set_printoptions(precision=3, suppress=True, linewidth=220)
S = M.nappe_plans(M.f_gauche); T = M.nappe_plans(M.f_tab); n, m = S.shape[:2]; print("stations", n, "points de la section", m)
F = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)]; B = BVHTree.FromPolygons(S.reshape(-1, 3).tolist(), F)
def h(x, a, f):
    P = np.array([G.uv(float(x), float(a), f)[0]]); o = M.PEAU.point(P)[0]; N = M.PEAU.normale(P)[0]; q, _, _, d = B.ray_cast((o + N * .5).tolist(), (-N).tolist(), 1.5); return np.nan if q is None else .5 - d
for f, nom in (("h", "dessus"), ("b", "dessous")):
    xs = np.linspace(201.5, 238.5, 38); A = [[h(x, a, f) for a in np.linspace((G.AILERON_H(x) - .7) if f == "h" else G.AILERON_B1(x) - .1, G.TAB_H(x) + .1 if f == "h" else G.TAB_B(x) + .2, 25)] for x in xs]; A = np.array(A); print(nom, "ecart min %.4f max %.4f (in, + = dehors)" % (np.nanmin(A), np.nanmax(A)))
c = np.array([[h(x, a, "b") for x in np.linspace(201.6, 207.3, 12)] for a in np.linspace(-164.4, -170.3, 8)]); print("sous la trappe (lignes a de -164.4 a -170.3, colonnes x de 201.6 a 207.3)\n", c)
# jour du compensateur : bord arriere de l'extrados de l'aileron (colonne 0) et bord avant du compensateur (colonne 3)
E, K = S[:, 0], T[:, 3]; x = np.linspace(200.5, 238.8, 60); ea = np.interp(x, E[:, 0], E[:, 2]); ka = np.interp(x, K[:, 0], K[:, 2]); ey = np.interp(x, E[:, 0], E[:, 1]); ky = np.interp(x, K[:, 0], K[:, 1]); print("jour en plan min %.4f max %.4f ; marche en hauteur min %.4f max %.4f" % ((ea - ka).min(), (ea - ka).max(), (ey - ky).min(), (ey - ky).max()))
a_, b_ = G.axe_tab(201.0), G.axe_tab(239.0); f = (x - a_[0]) / (b_[0] - a_[0]); Y = a_[1] + f * (b_[1] - a_[1]); Z = a_[2] + f * (b_[2] - a_[2]); print("axe du fut sous les bords : min %.4f max %.4f ; en plan par rapport au milieu du jour min %.4f max %.4f" % ((.5 * (ey + ky) - Y).min(), (.5 * (ey + ky) - Y).max(), (Z - .5 * (ea + ka)).min(), (Z - .5 * (ea + ka)).max()))
import os; sys.stdout.flush(); os._exit(0)
