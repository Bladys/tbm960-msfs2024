# -*- coding: utf-8 -*-
"""ombre_transfert.py : pour MES RENDUS seulement. L'export multiplie le rouge des cartes _COMP par la lumiere d'ensemble (socle/ensemble.py), calculee pour l'ancienne mise a plat. Ici cette lumiere est lue (jamais ecrite) et reportee, point le plus proche en position et en orientation, sur la mise a plat neuve.
Sorties : src/poste/rendu/CKP_{COQUE,SIEGES,VOLANTS}_COMP.png (2048). A NE PAS POSER : le socle doit recalculer sa lumiere d'ensemble."""
import json, os, sys
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from scipy import ndimage as nd
sys.dont_write_bytecode = True; T = "H:/TBM 980/TBM 960/TBM projet tempo/"; Q = T + "refonte/porte6/src/poste/"; sys.path.insert(0, T + "cockpit_d/socle"); import ensemble as EN
os.makedirs(Q + "rendu", exist_ok=True)
def tris(f, mat):
    d = np.load(f); X, NN, U = [], [], []
    for k, o in enumerate(json.loads(str(d["info"]))):
        if o["type"] != "MESH" or o["nom"].startswith("COQ_ARRIERE_PROV"): continue
        co, vi, uv, no, ls, lt, mi = (d["%d_%s" % (k, s)] for s in ("co", "vi", "uv", "no", "ls", "lt", "mi")); g = np.array([m.startswith(mat) for m in o["mats"]] + [False])[mi]
        for q in range(max(lt.max() - 2, 0)): e = g & (lt > q + 2); t = np.stack([ls[e], ls[e] + q + 1, ls[e] + q + 2], 1); X.append(co[vi[t]]); NN.append(no[t]); U.append(uv[t] * [1, -1] + [0, 1])
    return map(np.concatenate, (X, NN, U))
for z in sys.argv[1:] or ("coque", "sieges", "volants"):
    M = "CKP_" + z.upper(); F = EN.facteur(z, 2048); X, NN, U = tris(Q + z + "/avant.npz" if z != "volants" else Q + "volants/neuf.npz", M); ech = np.linalg.norm(X.reshape(-1, 3).max(0) - X.reshape(-1, 3).min(0)); s = 1.0 if ech < 10 else .0254
    a = np.linalg.norm(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]), axis=1); r = np.random.default_rng(1); i = np.concatenate([r.choice(len(X), 350000, p=a / a.sum()), np.arange(len(X))]); w = r.dirichlet((1, 1, 1), len(i)); p = np.einsum("nk,nkc->nc", w, X[i]) * s; n = np.einsum("nk,nkc->nc", w, NN[i]); u = np.einsum("nk,nkc->nc", w, U[i]); v = F[np.clip((u[:, 1] * 2048).astype(int), 0, 2047), np.clip((u[:, 0] * 2048).astype(int), 0, 2047)]; A = cKDTree(np.c_[p, n * .02])
    X, NN, U = tris(Q + z + "/neuf.npz", M); N = 1024; R = np.zeros((N, N), np.float32); m = np.zeros((N, N), bool); P_, Y_, X_ = [], [], []; q = U * N - .5
    for j in range(len(X)):
        t = q[j]; x0, y0 = np.maximum(np.floor(t.min(0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(t.max(0)).astype(int) + 1, N); D = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1])
        if abs(D) < 1e-9 or x1 <= x0 or y1 <= y0: continue
        gx, gy = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1)); b = ((gx - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (gy - t[0, 1])) / D; c = ((t[1, 0] - t[0, 0]) * (gy - t[0, 1]) - (gx - t[0, 0]) * (t[1, 1] - t[0, 1])) / D; e = (b >= -.3) & (c >= -.3) & (b + c <= 1.3)
        if e.any(): W = np.stack([1 - b[e] - c[e], b[e], c[e]], 1); P_.append(np.c_[W @ X[j] * s, W @ NN[j] * .02]); Y_.append(gy[e]); X_.append(gx[e])
    P_, Y_, X_ = map(np.concatenate, (P_, Y_, X_)); d_, k = A.query(P_, 6, workers=4); R[Y_, X_] = v[k].mean(1); m[Y_, X_] = True; y, x = nd.distance_transform_edt(~m, return_distances=False, return_indices=True); R = nd.gaussian_filter(R[y, x], .7)
    c = np.asarray(Image.open(Q + z + "/sortie/texture/%s_COMP.png" % M).convert("RGB").resize((2048, 2048), Image.BOX)).copy(); f = np.asarray(Image.fromarray(R).resize((2048, 2048), Image.BILINEAR)); c[..., 0] = np.clip(c[..., 0] * f + .5, 8, 255); Image.fromarray(c).save(Q + "rendu/%s_COMP.png" % M); print(z, "distance mediane du report %.1f mm" % (np.median(d_) * 1000), "rouge moyen", c[..., 0].mean().round(1))
