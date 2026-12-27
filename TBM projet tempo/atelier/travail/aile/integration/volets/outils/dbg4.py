# -*- coding: utf-8 -*-
import sys; W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.dont_write_bytecode = True; sys.path[:0] = [W + "/commun", W + "/aile"]
import chemin, famille as FA, file_attente, bpy, numpy as np, cotes_aile as G, pieces_aile_mecavolet as P, mouv_aile_mecavolet as V
import formes as FO
from mathutils.geometry import tessellate_polygon
from mathutils import Vector
np.set_printoptions(suppress=True, precision=3, linewidth=200)
for x in (200, 210, 220, 230, 234, 236, 238, 239, 240): print("doublure x", x, "longeron", round(float(G.LONGERON_AR(np.float64(x))), 3), "aileron B0", round(float(G.AILERON_B0(np.float64(x))), 3))
a = np.linspace(-163, -161, 5); print("x_bout saumon b", [round(float(G.x_bout("saumon", np.array([q]), "b")[0]), 3) for q in a])
# croisements dans les contours donnes a _face
def seg(p, q, r, s):
    d1, d2 = q - p, s - r; k = d1[0] * d2[1] - d1[1] * d2[0]
    if abs(k) < 1e-12: return None
    w = r - p; t, u = (w[0] * d2[1] - w[1] * d2[0]) / k, (w[0] * d1[1] - w[1] * d1[0]) / k; return p + t * d1 if 1e-6 < t < 1 - 1e-6 and 1e-6 < u < 1 - 1e-6 else None
piece = [""]; vus = set(); vieux = P._face
def face(B, z, haut, fin, du=0.0):
    S = [(i, j, np.array(b[j][:2], float), np.array(b[(j + 1) % len(b)][:2], float)) for i, b in enumerate(B) for j in range(len(b))]
    for m in range(len(S)):
        for n in range(m + 1, len(S)):
            x = seg(S[m][2], S[m][3], S[n][2], S[n][3])
            if x is not None:
                c = (piece[0], round(x[0], 1), round(x[1], 1))
                if c not in vus: vus.add(c); print("CROISE", piece[0], "z %.1f sens %d contours %d et %d (%d et %d points) en" % (z, haut, S[m][0], S[n][0], len(B[S[m][0]]), len(B[S[n][0]])), x)
    return vieux(B, z, haut, fin, du)
P._face = face
for nom in ("rail_i", "rail_e", "rail_c", "chape_c", "attaches_c"): piece[0] = nom; getattr(P, nom)()
for j in range(4):
    piece[0] = "ferrure%d" % j; P.ferrure(j)
for f in ("lanieres", "supports", "chapes"):
    if hasattr(P, f): piece[0] = f; getattr(P, f)()
print("fini", len(vus))
