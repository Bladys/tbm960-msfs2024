# -*- coding: utf-8 -*-
"""mesures.py : chiffres avant / apres des pieces du poste (triangles, densite, teinte et ecart type de la moquette comme le jeu l'affiche : carte de base x grain, faces retournees par le controle du socle)."""
import json, numpy as np
from PIL import Image
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; Q = T + "refonte/porte6/src/poste/"; N = 4096
def lit(f): d = np.load(f); return d, json.loads(str(d["info"]))
def dens(d, I, nom, mat=""):
    X, U = [], []
    for k, o in enumerate(I):
        if o["type"] != "MESH" or o["nom"] != nom: continue
        co, vi, uv, ls, lt, mi = (d["%d_%s" % (k, s)] for s in ("co", "vi", "uv", "ls", "lt", "mi")); g = np.array([mat in m for m in o["mats"]])[mi]
        for q in range(lt.max() - 2): e = g & (lt > q + 2); t = np.stack([ls[e], ls[e] + q + 1, ls[e] + q + 2], 1); X.append(co[vi[t]]); U.append(uv[t] * N)
    X, U = np.concatenate(X), np.concatenate(U); a = np.linalg.norm(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]), axis=1).sum() / 2; p, q = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; b = np.abs(p[:, 0] * q[:, 1] - p[:, 1] * q[:, 0]).sum() / 2; return a, np.sqrt(b / a) / 1000
tot = lambda d, I: sum(int((d["%d_lt" % k] - 2).sum()) for k, o in enumerate(I) if o["type"] == "MESH" and not o["nom"].startswith("COQ_ARRIERE"))
S = 0
for z in ("coque", "sieges"):
    a, b = lit(Q + z + "/avant.npz"), lit(Q + z + "/neuf.npz"); ta, tb = tot(*a), tot(*b); S += tb - ta; print(z, "triangles", ta, "->", tb, "; noms de noeuds identiques", sorted(o["nom"] for o in a[1]) == sorted(o["nom"] for o in b[1]))
    if z == "coque":
        for n in ("COQ_CLOISON", "COQ_PLANCHER"): print("  ", n, "px/mm", *["%.2f" % dens(*x, n)[1] for x in (a, b)], "| moquette seule", *["%.2f" % dens(*x, n, "MOQ")[1] if n == "COQ_PLANCHER" else "" for x in (a, b)])
print("total", "%+d triangles (volants : 0)" % S)
for n, f, det, c in (("avant", T + "cockpit_d/zones/coque/sortie/texture/CKP_COQUE_ALBD.png", None, 0), ("apres", Q + "coque/sortie/texture/CKP_COQUE_ALBD.png", Q + "moquette/TBM960_DETAIL_MOQUETTE_ALBD.png", 1)):
    d, I = lit(Q + "coque/avant.npz"); k = next(k for k, o in enumerate(I) if o["nom"] == "COQ_PLANCHER"); A = np.asarray(Image.open(f).convert("RGB")).astype(float); uv, ls, mi, co, vi, lt = (d["%d_%s" % (k, s)] for s in ("uv", "ls", "mi", "co", "vi", "lt")); r = np.random.default_rng(1); L = []; m = [i for i in range(len(ls)) if "MOQ" in I[k]["mats"][mi[i]]]; ar = np.array([np.linalg.norm(np.cross(co[vi[ls[i] + 1]] - co[vi[ls[i]]], co[vi[ls[i] + 2]] - co[vi[ls[i]]])) for i in m]); w = r.choice(m, 60000, p=ar / ar.sum()); j = 1 + (r.random(60000) * (lt[w] - 2)).astype(int); b = r.dirichlet((1, 1, 1), 60000); u = b[:, :1] * uv[ls[w]] + b[:, 1:2] * uv[ls[w] + j] + b[:, 2:] * uv[ls[w] + j + 1]; P = np.clip((u * [N, -N] + [0, N]).astype(int), 0, N - 1); V = A[P[:, 1], P[:, 0]]
    if det: D = np.asarray(Image.open(det).convert("RGB")).astype(float); g = r.integers(0, D.shape[0], (60000, 2)); V = np.clip(V * D[g[:, 0], g[:, 1]] / 128, 0, 255)
    print("moquette", n, "teinte", V.mean(0).round(1), "ecart type", V.std(0).round(1))
a, b = (json.load(open(Q + "sieges/%s/controle.json" % s, encoding="utf-8")) for s in ("avant", "sortie"))
for k in ("vues_de_dos", "confondues", "collisions"): print(k, "\n   avant", json.dumps(a[k])[:900], "\n   apres", json.dumps(b[k])[:900])
