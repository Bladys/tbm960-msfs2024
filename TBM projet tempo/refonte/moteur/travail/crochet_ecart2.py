# -*- coding: utf-8 -*-
"""Comme crochet_ecart.py, mais avec la barre corrigee (pied sur la vraie position) et la formule de rangement du script d'origine (_tirant)."""
import sys, io, contextlib, inspect; from unittest.mock import MagicMock; sys.dont_write_bytecode = True; TR = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail/"
for m in ("bpy", "bmesh", "mathutils.bvhtree"): sys.modules[m] = MagicMock()
sys.path.insert(0, TR); import mathutils_np; sys.modules["mathutils"] = sys.modules["mathutils.geometry"] = mathutils_np; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/avion/src")
import numpy as np
with contextlib.redirect_stdout(io.StringIO()): import pieces_capot as P
s = inspect.getsource(P._tirant); s2 = s.replace("np.array([-c * .36, -.20, .36])", "np.array([-c * .10, -.44, .38])").replace("def _tirant(", "def _tirant2("); assert s2.count(".44") == 1; exec(s2, P.__dict__)
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/pause_2412/retour_2512")
from scene import charge
from scipy.spatial import cKDTree
IN = .0254; S = [s for s in charge(["CAPOT"], dict(CAPOT={"CAPOT_PORTE_G": 0.0, "CAPOT_PORTE_D": 0.0})) if not s["noeud"].startswith("IMMAT")]
def pts(tri, pas):
    a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]; l = np.sqrt(np.maximum.reduce([((a - b) ** 2).sum(1), ((b - c) ** 2).sum(1), ((c - a) ** 2).sum(1)])); k = np.clip(np.ceil(l / pas).astype(int), 1, 80); X = []
    for m in np.unique(k):
        u, v = np.meshgrid(np.arange(m + 1), np.arange(m + 1)); q = u + v <= m; u, v = u[q] / m, v[q] / m; g = k == m; X.append((a[g][:, None] * (1 - u - v)[None, :, None] + b[g][:, None] * u[None, :, None] + c[g][:, None] * v[None, :, None]).reshape(-1, 3))
    return np.concatenate(X)
def ligne(P_, n=16): P_ = np.asarray(P_, float); return np.concatenate([a + (b - a) * np.linspace(0, 1, n)[:, None] for a, b in zip(P_[:-1], P_[1:])])
Z = ligne([(20.60, 10.93, -3.85 - 65.11), (20.60, 10.23, -3.85 - 65.09), (20.72, 10.20, -3.85 - 66.33), (20.72, 9.28, -3.85 - 66.30)])
for nom, T in (("aujourd'hui", P._tirant(1)), ("pied corrige", P._tirant2(1))):
    q, d0, r = T["q"], T["d0"], T["range_"]; H = r(Z); f = r(np.array([T["F"], T["F"]]))[0]; print(nom, "pivot", q.round(2), "d0", d0.round(3), "bout de barre range (%.2f, %.2f, s %.2f)" % (H[0][0], H[0][1], -3.85 - H[0][2]), "ecart du depart du crochet a l'axe %.2f" % np.linalg.norm((H[0] - q) - ((H[0] - q) @ d0) * d0), flush=True)
    ce = np.array([0, 4.0, H[0][2]]); n = ce - H[0]; n -= (n @ d0) * d0; n /= np.linalg.norm(n); X = np.concatenate([pts(s["V"][((s["V"] / IN).min((0, 1)) < 1e9)] / IN, .06) for s in []] or [np.zeros((0, 3))]); L = []
    for s_ in S:
        if not s_["noeud"].startswith("PORTE_G"): continue
        p = s_["V"] / IN; m = ((p.max(1) > H.min(0) - 3) & (p.min(1) < H.max(0) + 3)).all(1); L.append(pts(p[m], .05)) if m.any() else None
    K = cKDTree(np.concatenate(L)); ligne_b = np.array([q + d0 * k for k in np.linspace(4, float((H[0] - q) @ d0), 80)]); print("   barre elle-meme : au plus pres %.2f in de la porte (rayon .1925)" % K.query(ligne_b[40:])[0].min())
    for ang in range(0, 360, 30):
        t = np.radians(ang); Q = H - q; R = q + Q * np.cos(t) + np.cross(d0, Q) * np.sin(t) + np.outer(Q @ d0, d0) * (1 - np.cos(t)); e = [(h, K.query(R + n * h)[0].min()) for h in np.arange(0, 1.01, .05)]; ok = [x for x in e if x[1] >= .17]
        print("   angle %3d : ecart 0 -> %.2f in ; libre a partir de %s" % (ang, e[0][1], "%.2f in" % ok[0][0] if ok else "plus de 1 in"), flush=True)
