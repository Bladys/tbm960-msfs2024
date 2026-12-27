import sys; sys.argv = ["x"]
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/")
import numpy as np, t31 as T
V = T.Vue("ndnrym"); g = "COMPAS_HAUT"; L = T.LOC[g]; LH = float(np.linalg.norm(np.array(T.K.COMPAS_GENOU_T) - np.array(T.K.COMPAS_HAUT_T))); print("LH", LH, "etat", V.et)
def uv(X, Y): return X / 1000 * .22 * 1172, (.33 + Y / 689 * .19) * 938          # pixel affiche de n4 (moitie gauche) -> cadre
def xy(p): return p[0] / (.22 * 1172) * 1000, (p[1] / 938 - .33) / .19 * 689
# centre du genou projete, au plan de l'ecrou (x .80)
for x in (.60, .75, .845, 1.0): print("axe du genou x %.2f ->" % x, np.round(xy(V.proj(g, [[x, LH, 0]], L)[0]), 1))
for x in (.60, .88):
    print("cercle r .49 plan x %.2f" % x, [tuple(np.round(xy(p), 0)) for p in V.proj(g, [[x, LH - .49 * np.cos(a), .49 * np.sin(a)] for a in np.radians([-60, -30, 0, 30, 60])], L)])
P = [(640, 270), (655, 330), (680, 420), (705, 500), (730, 560)]
for dx, dy, n in ((0, 0, "brut"), (-20, -65, "recale sur le disque")):
    for x in (.64, .75, .88): print(n, "x %.2f" % x, [(round(float(q[1] - LH), 3), round(float(q[2]), 3)) for q in (V.rayon(g, *uv(a + dx, b + dy), x, L) for a, b in P)])
