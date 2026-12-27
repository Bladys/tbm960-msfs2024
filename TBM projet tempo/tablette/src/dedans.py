import numpy as np, os, geo as G, json
np.set_printoptions(precision=4, suppress=True)
f = G.Modele(os.path.join(G.MOD, "TBM960_FUSELAGE_LOD0.gltf")); g = json.load(open("../sortie/config/logement.json")); x0, x1, y0, y1 = g["fente"]; t5 = np.tan(np.radians(5))
for nom, cle, mat, X, I in f.morceaux(None):
    a = f.ancetres(cle[0])
    if "PORTE_PILOTE" in a: continue
    T = X[I]; lo, hi = T.min(1), T.max(1)
    k = np.flatnonzero((hi[:, 0] > x0) & (lo[:, 0] < x1) & (hi[:, 2] > g["fond"] + .0005) & (lo[:, 2] < -2.64) & (hi[:, 1] > .444) & (lo[:, 1] < .484))
    if not len(k): continue
    # garde ceux qui passent vraiment dans le fourreau (coupe par points)
    r = np.random.default_rng(0).random((400, 2)); r = np.where(r.sum(1, keepdims=True) > 1, 1 - r, r)
    for i in k:
        P = T[i][0] + r[:, :1] * (T[i][1] - T[i][0]) + r[:, 1:] * (T[i][2] - T[i][0]); ym = (P[:, 2] - g["fond"]) * t5
        q = (P[:, 0] > x0) & (P[:, 0] < x1) & (P[:, 2] > g["fond"] + .0005) & (P[:, 2] < -2.645) & (P[:, 1] > y0 - ym) & (P[:, 1] < y1 - ym)
        if q.any():
            n = np.cross(T[i][1] - T[i][0], T[i][2] - T[i][0]); n /= np.linalg.norm(n); print(nom, mat.get("name"), i, "n", n.round(2), "sommets", T[i].round(4).tolist())
