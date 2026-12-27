# -*- coding: utf-8 -*-
"""Bouts coiffes d'une simple bague : on suit les contacts de proche en proche, sans repasser par le tube ; un bout qui n'atteint aucune grosse piece est libre."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from base import *
import pickle
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from bouts_outils import nuage
G = pickle.load(open(TR + "sources.pkl", "rb")); NOM = [n for n in G if not n.startswith(("TIGE", "TIRANT", "FERRURE_TIRANT", "CROCHET"))]; tri = [G[n]["tri"] for n in NOM]; lab = [n for n in NOM]; tid = [G[n]["tid"] for n in NOM]
src = cKDTree(nuage(np.concatenate(tri), .16)[0])
for s in charge(["MOTEUR", "CAPOT", "FUSELAGE"], {}):
    if s["noeud"].startswith(("TIGE_", "TIRANT_", "MOTEUR_PUITS")): continue
    q = s["V"] / IN; q = q[(q[:, :, 2].min(1) > -90) & (q[:, :, 2].max(1) < 12)]
    if s["module"] == "MOTEUR" and len(q): q = q[src.query(q.mean(1), workers=2)[0] > .22]
    if len(q): tri.append(q); lab.append("jeu:" + s["noeud"]); tid.append(np.full(len(q), -1))
sh, base_, nom = [], 0, []
for q, n in zip(tri, lab):
    u, i = np.unique(np.round(q.reshape(-1, 3), 3), axis=0, return_inverse=True); i = i.reshape(-1, 3); a = np.r_[i[:, 0], i[:, 1]]; b = np.r_[i[:, 1], i[:, 2]]; c, l = connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(len(u), len(u))), False); sh.append(l[i[:, 0]] + base_); base_ += c; nom += [n] * c
sh = np.concatenate(sh); tid = np.concatenate(tid); tri = np.concatenate(tri); print(len(tri), "triangles", base_, "coques", flush=True)
X, k = nuage(tri, .09); T_ = cKDTree(X); s_ = sh[k]; o = np.argsort(s_, kind="stable"); deb = np.searchsorted(s_[o], np.arange(base_ + 1)); mn = np.full((base_, 3), 1e9); mx = -mn; np.minimum.at(mn, s_, X); np.maximum.at(mx, s_, X); diag = np.linalg.norm(mx - mn, axis=1)
def voisins(c, sauf, n=400):
    p = X[o[deb[c]:deb[c + 1]]]; p = p[:: max(1, len(p) // n)]; r = set()
    for j in T_.query_ball_point(p, .10): r.update(s_[j])
    return r - sauf - {c}
R = []
for n in NOM:
    for t in G[n]["tubes"]:
        if n.startswith("BATI"): continue
        moi = set(np.unique(sh[tid == t["no"]]).tolist())
        for i in (0, 1):
            c = t["P"][0 if i == 0 else -1]; r = float(t["r"][0 if i == 0 else -1]); j = np.array(T_.query_ball_point(c, r + .14), int); d = np.linalg.norm(X[j] - c, axis=1) if len(j) else np.zeros(0); f = [x for x in np.unique(s_[j]) if x not in moi] if len(j) else []; vu, big = set(f), None; q = list(f)
            while q and big is None and len(vu) < 60:
                a = q.pop(0)
                if diag[a] > max(6 * r, 3.0): big = a; break
                for b in voisins(a, moi | vu): vu.add(b); q.append(b)
            R.append(dict(piece=n, no=t["no"], qui=t["qui"][0][:2], bout=i, c=c, r=r, contact=sorted({nom[a] for a in f}), gros=nom[big] if big is not None else None, taille=float(diag[big]) if big is not None else 0, bagues=len(vu)))
pickle.dump(R, open(TR + "bouts2.pkl", "wb")); L = [b for b in R if b["gros"] is None]; print(len(R), "bouts ;", len(L), "sans aucune grosse piece au bout")
for b in L: print("n%3d %-20s %-24s %-5s (%6.2f,%6.2f, s%6.2f) r %.2f  bagues %d %s" % (b["no"], b["piece"], "%s:%d" % tuple(b["qui"]), "debut" if b["bout"] == 0 else "fin", b["c"][0], b["c"][1], -3.85 - b["c"][2], b["r"], b["bagues"], ",".join(b["contact"])))
