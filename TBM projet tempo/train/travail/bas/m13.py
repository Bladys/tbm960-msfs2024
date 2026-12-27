import sys; sys.argv = ["x"]
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/")
import numpy as np, t31 as T
V = T.Vue("ndnrym"); g = "COMPAS_HAUT"; L = T.LOC[g]; LH = float(np.linalg.norm(np.array(T.K.COMPAS_GENOU_T) - np.array(T.K.COMPAS_HAUT_T)))
def uv(X, Y): return X / 1000 * .22 * 1172, (.33 + Y / 689 * .19) * 938
def xy(p): return p[0] / (.22 * 1172) * 1000, (p[1] / 938 - .33) / .19 * 689
c = np.mean([xy(V.proj(g, [[x, LH, 0]], L)[0]) for x in (.60, .72)], 0); print("centre calcule de la bague", c.round(1)); d = np.array([362, 452]) - c; print("decalage photo - modele", d.round(1))
P = [(640, 270), (655, 330), (680, 420), (705, 500), (730, 560)]                       # ligne d'ombre de l'epaulement
for x in (.60, .72, .84): print("ligne vue au plan x %.2f : s-LH, w" % x, [(round(float(q[1] - LH), 3), round(float(q[2]), 3)) for q in (V.rayon(g, *uv(a - d[0], b - d[1]), x, L) for a, b in P)])
# arete du bras au plan x .844 pour differentes positions de l'epaulement : ou tomberait-elle sur la photo ?
for s in (.60, .66, .70, .74, .78): print("epaulement a LH-%.2f : arete x .84 ->" % s, [tuple((np.array(xy(p)) + d).round(0)) for p in V.proj(g, [[.84, LH - s, w] for w in (-.28, 0, .25, .44)], L)], " pied x .60 ->", [tuple((np.array(xy(p)) + d).round(0)) for p in V.proj(g, [[.60, LH - s, w] for w in (-.28, .44)], L)])
