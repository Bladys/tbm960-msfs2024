# -*- coding: utf-8 -*-
"""Superpose les aretes du modele (bande haute, garde, plaque) sur la photo 07b, camera calee (points u, v, n de la bande BD, mm)."""
import sys, math, numpy as np
sys.argv = ["apercu.py", "bas"]; import runpy
E = runpy.run_path("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/src/apercu.py", run_name="__main__")
import disj as DJ
from PIL import Image, ImageDraw
f, rv, tv = 1184.6, np.array([89.273, 14.608, -4.939]), np.array([-46.82, -44.859, 387.115])
th = np.linalg.norm(rv); k = rv / th; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); Rm = np.eye(3) + math.sin(th) * K + (1 - math.cos(th)) * K @ K
def proj(X): c = np.atleast_2d(X) @ Rm.T + tv; return np.stack([504 + f * c[:, 0] / c[:, 2], 384 + f * c[:, 1] / c[:, 2]], 1), c[:, 2]
im = Image.open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/photos/images/07b_disjoncteurs_bloc_haut.jpg").convert("RGB"); Z = 3
x0, y0, x1, y1 = [int(v) for v in (sys.argv[2:6] if len(sys.argv) > 5 else (300, 150, 860, 520))]
c = im.crop((x0, y0, x1, y1)).resize(((x1 - x0) * Z, (y1 - y0) * Z), Image.LANCZOS); nu = c.copy(); d = ImageDraw.Draw(c); BD = DJ.BD
uvn = lambda V: np.array([BD.uv(p)[:3] for p in V], float)
print("n test", BD.uv(BD.p(10, 5, 7)))
for nom, ou, V, T, F in E["SCENE"]:
    if ou != "BAS" or not nom.startswith("DIS") or "GRAV" in nom: continue
    if nom not in ("DIS_002", "DIS_002_FIXE", "DIS_001", "DIS_001_FIXE", "DIS_COFFRET") and not (nom[:7] in ["DIS_%03d" % i for i in list(range(3, 9)) + [9, 10, 11, 12, 13, 19, 20]]): continue
    q, z = proj(uvn(V)); col = {"DIS_002": (255, 255, 0), "DIS_002_FIXE": (0, 255, 255), "DIS_001": (255, 0, 255), "DIS_COFFRET": (0, 90, 255)}.get(nom, (0, 255, 90)); A = {}
    N = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
    for i, t in enumerate(T):
        for a, b in ((0, 1), (1, 2), (2, 0)):
            pa, pb = tuple(np.round(V[t[a]], 4)), tuple(np.round(V[t[b]], 4)); A.setdefault((min(pa, pb), max(pa, pb)), []).append((N[i], t[a], t[b]))
    for e, L in A.items():
        if len(L) == 2 and abs(L[0][0] @ L[1][0]) > .985: continue
        a, b = L[0][1:]
        if min(z[a], z[b]) < 10: continue
        d.line([tuple((q[a] - (x0, y0)) * Z), tuple((q[b] - (x0, y0)) * Z)], fill=col, width=1)
S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; c.save(S + "pose07b.png"); nu.save(S + "nu07b.png"); print(c.size)
