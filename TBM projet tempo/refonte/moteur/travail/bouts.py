# -*- coding: utf-8 -*-
"""Chaque bout de tube : touche-t-il quelque chose ? Distance a la surface etrangere la plus proche, part du tour couverte, distance devant le bout."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from base import *
import pickle
from scipy.spatial import cKDTree
G = pickle.load(open(TR + "sources.pkl", "rb")); NOM = list(G)
def nuage(tri, pas, graine=0):
    e = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) / 2; n = np.maximum(1, np.ceil(e / pas ** 2)).astype(int); k = np.repeat(np.arange(len(tri)), n); r = np.random.default_rng(graine).random((len(k), 2)); s = np.sqrt(r[:, 0]); w = np.c_[1 - s, s * (1 - r[:, 1]), s * r[:, 1]]; return np.einsum("pk,pkc->pc", w, tri[k]), k
B = [(n, t, i) for n in NOM for t in G[n]["tubes"] for i in (0, 1) if not n.startswith(("TIGE", "BATI"))]
E = np.array([t["P"][0 if i == 0 else -1] for n, t, i in B]); arbre = cKDTree(E)
tri, pc, tid, fin = [], [], [], []
for a, n in enumerate(NOM):
    if n.startswith(("TIGE", "TIRANT", "FERRURE_TIRANT")): continue
    q = G[n]["tri"]; tri.append(q); pc.append(np.full(len(q), a)); tid.append(G[n]["tid"]); fin += list(G[n]["fin"])
# pieces faites dans Blender (plenum, conduits...) et capot : reprises du fichier du jeu, la ou aucune source rejouee ne passe
S = charge(["MOTEUR", "CAPOT", "FUSELAGE"], {}); J = [(s["noeud"], s["V"] / IN) for s in S if s["noeud"] not in ("TIGE_G_MESH", "TIGE_D_MESH", "TIRANT_G_MESH", "TIRANT_D_MESH")]; src = cKDTree(nuage(np.concatenate(tri), .16)[0])
NJ = []
for n, q in J:
    d = src.query(q.mean(1), workers=2)[0]; m = d > .22; m &= arbre.query(q.mean(1), workers=2)[0] < 14; q = q[m]; NOM.append("jeu:" + n); tri.append(q); pc.append(np.full(len(q), len(NOM) - 1)); tid.append(np.full(len(q), -1)); fin += [""] * len(q)
tri, pc, tid, fin = np.concatenate(tri), np.concatenate(pc), np.concatenate(tid), np.array(fin, object); ray = np.linalg.norm(tri - tri.mean(1, keepdims=True), axis=2).max(1); pr = arbre.query(tri.mean(1), workers=2)[0] < ray + 1.6; ix = np.nonzero(pr)[0]; X, k = nuage(tri[ix], .055); k = ix[k]; T_ = cKDTree(X); R = []
for (n, t, i) in B:
    P = t["P"]; c = P[0] if i == 0 else P[-1]; v = P[0] - P[1] if i == 0 else P[-1] - P[-2]; j = 1
    while np.linalg.norm(v) < 1e-6: j += 1; v = P[0] - P[j] if i == 0 else P[-1] - P[-1 - j]
    v = v / np.linalg.norm(v); r = float(t["r"][0 if i == 0 else -1]); a = np.cross(v, (0, 1, 0) if abs(v[1]) < .9 else (1, 0, 0)); a /= np.linalg.norm(a); b = np.cross(v, a); f = np.linspace(0, 2 * np.pi, 17)[:-1]; A = c + r * (np.cos(f)[:, None] * a + np.sin(f)[:, None] * b)
    L = np.array(T_.query_ball_point(c, max(1.5, r * 1.6)), int); L = L[tid[k[L]] != t["no"]] if len(L) else L
    if not len(L): R.append((n, t, i, c, v, r, 9, 9, 0, 9, "rien", "")); continue
    Y = X[L]; D = np.linalg.norm(A[:, None] - Y[None], axis=2); m = D.min(1); w = Y - c; ax = w @ v; ra = np.linalg.norm(w - ax[:, None] * v, axis=1); g = ax[(ra < .75 * r) & (ax > -.35)]; near = pc[k[L[np.unravel_index(D.argmin(), D.shape)[1]]]]; nf = fin[k[L[np.unravel_index(D.argmin(), D.shape)[1]]]]; cnt = np.bincount(pc[k[L]][D.min(0) < .15], minlength=len(NOM)); R.append((n, t, i, c, v, r, m.min(), np.median(m), (m < max(.09, .22 * r)).mean(), np.abs(g).min() if len(g) else 9, NOM[near], nf))
pickle.dump([dict(piece=q[0], no=q[1]["no"], qui=q[1]["qui"], fin=q[1]["fin"], n=q[1]["n"], bout=q[2], c=q[3], v=q[4], r=q[5], dmin=q[6], dmed=q[7], part=q[8], face=q[9], voisin=q[10], vfin=q[11]) for q in R], open(TR + "bouts.pkl", "wb"))
def etat(q): return "LIBRE" if q[6] > .10 and q[9] > .25 else "effleure" if q[8] < .4 and q[9] > .25 else "ok"
c_ = {}
for q in R: c_[etat(q)] = c_.get(etat(q), 0) + 1
print(c_)
for q in R:
    e = etat(q)
    if e == "ok": continue
    print("%-8s n%3d %-20s %-24s %-5s (%6.2f,%6.2f, s%6.2f) r %.3f  jour mini %.2f median %.2f tour couvert %3d %% devant %s  voisin %s" % (e, q[1]["no"], q[0], "%s:%d" % q[1]["qui"][0][:2], "debut" if q[2] == 0 else "fin", q[3][0], q[3][1], -3.85 - q[3][2], q[5], q[6], q[7], 100 * q[8], "%.2f" % q[9] if q[9] < 9 else "-", q[10] + " " + str(q[11])))
