"""python essai_formes.py <atlas.py> <tout.npz> <couleur.png> <cote> : execute range_formes hors de Blender (objets factices), puis mesure remplissage, recouvrements et distance entre matieres"""
import re, sys, math, time, numpy as np; from PIL import Image; from types import SimpleNamespace as NS; from scipy import ndimage as ND; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
s = open(sys.argv[1], encoding="utf-8").read(); g = dict(np=np, math=math, time=time, CELLULE=400.0); i = s.index("def _masques"); exec(s[i:s.index("def range_atlas")], g)
Z = np.load(sys.argv[2]); cote = int(sys.argv[4]); q = np.array([str(m) == "TBM960_EMPENNAGE" for m in Z["mats"]])[Z["M"]]; P, U, K = Z["P"][q], Z["U"][q], Z["K"][q]; C = np.asarray(Image.open(sys.argv[3]).convert("RGB")).astype(int); S = C.shape[0]
print("sommets par triangle, planche Q : %.3f" % (len(np.unique(np.c_[np.repeat(K, 3), np.round(P.reshape(-1, 3), 4), np.round(Z["N"][q].reshape(-1, 3), 2), np.round(U.reshape(-1, 2), 5)], axis=0)) / len(U)), " tout l'essai : %.3f" % (len(np.unique(np.c_[np.repeat(Z["K"], 3), np.repeat(Z["M"], 3), np.round(Z["P"].reshape(-1, 3), 4), np.round(Z["N"].reshape(-1, 3), 2), np.round(Z["U"].reshape(-1, 2), 5)], axis=0)) / len(Z["U"])))
_, v = np.unique(np.round(U.reshape(-1, 2) * 1e6).astype(np.int64), axis=0, return_inverse=True); v = v.reshape(-1, 3); n = v.max() + 1; _, h = connected_components(coo_matrix((np.ones(2 * len(v)), (np.r_[v[:, 0], v[:, 1]], np.r_[v[:, 1], v[:, 2]])), (n, n))); _, il = np.unique(h[v[:, 0]], return_inverse=True)
ar = np.abs(np.cross(U[:, 1] - U[:, 0], U[:, 2] - U[:, 0])); cl = np.zeros(il.max() + 1, int); V = {}
for i in range(len(cl)): k = np.nonzero(il == i)[0]; c = U[k[ar[k].argmax()]].mean(0); x = C[min(S - 1, int((1 - c[1]) * S)), min(S - 1, int(c[0] * S))] // 24; cl[i] = V.setdefault(tuple(x.tolist()), len(V))
u = (U * 2048 / 11.1); mn = np.full((len(cl), 2), 1e9); np.minimum.at(mn, np.repeat(il, 3), u.reshape(-1, 2)); u = (u - mn[il][:, None] + 1) / 400 + np.stack([il % 30, il // 30], 1)[:, None]
D = dict(uv=u.reshape(-1, 2).copy(), st=np.arange(len(u)) * 3, tt=np.full(len(u), 3), mi=cl[il], fl=np.repeat(np.arange(len(u)), 3), nf=len(u)); R = {}
g["coins"] = lambda me: D; g["ecrit_uv"] = lambda me, w: R.update(uv=w.copy()); o = NS(data=NS(materials=[NS(name=str(k)) for k in V])); g["range_formes"]([(o, None)], 4 / cote)
w = R["uv"].reshape(-1, 3, 2); I = np.full((cote, cote), -1, np.int32); deux = 0; print("bornes UV", w.min().round(5), w.max().round(5))
for i in range(len(w)):
    a = w[i] * cote - .5; x0, y0 = np.floor(a.min(0)).astype(int); x1, y1 = np.ceil(a.max(0)).astype(int); d = (a[1, 0] - a[0, 0]) * (a[2, 1] - a[0, 1]) - (a[2, 0] - a[0, 0]) * (a[1, 1] - a[0, 1])
    if abs(d) < 1e-9: continue
    X, Y = np.meshgrid(np.arange(max(x0, 0), min(x1, cote - 1) + 1), np.arange(max(y0, 0), min(y1, cote - 1) + 1)); s_ = ((X - a[0, 0]) * (a[2, 1] - a[0, 1]) - (a[2, 0] - a[0, 0]) * (Y - a[0, 1])) / d; t = ((a[1, 0] - a[0, 0]) * (Y - a[0, 1]) - (X - a[0, 0]) * (a[1, 1] - a[0, 1])) / d; m = (s_ >= 0) & (t >= 0) & (s_ + t <= 1); y, x = Y[m], X[m]; c = I[y, x]; deux += int(((c >= 0) & (c != il[i])).sum()); I[y, x] = il[i]
print("occupes %.1f %%, pixels a deux ilots %d" % (100 * (I >= 0).mean(), deux)); M = np.where(I >= 0, cl[np.maximum(I, 0)], -1); mini = 1e9
for k in range(len(V)):
    if (M == k).any(): e = ND.distance_transform_edt(M != k); z = (M >= 0) & (M != k); mini = min(mini, e[z].min())
e = [ND.distance_transform_edt(I != i)[(I >= 0) & (I != i)].min() for i in np.argsort(-np.bincount(il))[:12]]; print("distance mini entre matieres %.1f px, entre ilots (12 plus grands) %.1f px, a %d" % (mini, min(e), cote))
