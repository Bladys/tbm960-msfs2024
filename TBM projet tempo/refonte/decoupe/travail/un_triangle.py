# le triangle du niveau 0 dont la place dans l'image differe de l'ancien modele : lequel, et y a-t-il un jumeau au meme endroit dans l'ancien ?
import sys, os
sys.path.insert(0, "refonte/avion/src"); import numpy as np
from gltf_np import Modele
from scipy.spatial import cKDTree
def soupe(f):
    g = Modele(f); W = g.mondes(); X, U, M, N, R = [], [], [], [], []
    for i, n in enumerate(g.N):
        if "mesh" not in n: continue
        for p in g.j["meshes"][n["mesh"]]["primitives"]:
            a = p["attributes"]; I = g.lit(p["indices"]).reshape(-1, 3); P = g.lit(a["POSITION"]).astype(float); P = (W[i] @ np.c_[P, np.ones(len(P))].T).T[:, :3]; X.append(P[I]); U.append(g.lit(a["TEXCOORD_0"]).astype(float)[I] if "TEXCOORD_0" in a else np.zeros((len(I), 3, 2))); m = g.j["materials"][p["material"]]["name"] if "material" in p else ""; M += [m] * len(I); N += [n["name"]] * len(I)
    return np.concatenate(X), np.concatenate(U), np.array(M), np.array(N)
A = soupe("refonte/avion/reference_model/TBM960_FUSELAGE_LOD0.gltf"); B = soupe("refonte/avion/projet/model/TBM960_EMPENNAGE_LOD0.gltf")
t = cKDTree(A[0].mean(1)); L = t.query_ball_point(B[0].mean(1), 2e-5)
for k, l in enumerate(L):
    l = [i for i in l if A[2][i] == B[2][k]]
    if not l: continue
    e = []
    for i in l:
        d = np.linalg.norm(A[0][i][:, None] - B[0][k][None], axis=2); o = d.argmin(0); e.append((d.min(0).max(), np.abs(A[1][i][o] - B[1][k]).max(), i))
    e.sort(); bons = [x for x in e if x[0] < 2e-5]
    if bons and bons[0][1] > 1e-4 or (len(bons) > 1 and max(x[1] for x in bons) > 1e-4):
        print("triangle", k, B[3][k], B[2][k], "centre", B[0][k].mean(0).round(4), "cotes mm", (1000 * np.linalg.norm(B[0][k] - np.roll(B[0][k], 1, 0), axis=1)).round(2)); print("   image dans le nouveau", B[1][k].round(4).tolist())
        for x in bons: print("   ancien %d : place %.5f mm, image %.5f %s" % (x[2], x[0] * 1000, x[1], A[1][x[2]].round(4).tolist()))
