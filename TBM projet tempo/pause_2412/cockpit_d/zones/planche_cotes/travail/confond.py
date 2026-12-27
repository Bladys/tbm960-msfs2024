# -*- coding: utf-8 -*-
"""confond.py noeud ... : faces confondues a l'interieur d'un meme objet (memes seuils que controle.confondues), avec leur place en mm."""
import sys, numpy as np
SRC = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src"; sys.path.insert(0, SRC); noms = sys.argv[1:]; sys.argv = ["apercu.py"]
import apercu, familles as F, pieces as P
fam = dict(usb_a=F.usb_a, usb_c=F.usb_c, micro=lambda: F.capot("noir_satin", {"MICRO": (0, 3.6, 12, 4.2)}, "face_legende", nom="MICRO", tete=-1), dump=lambda: F.capot("rouge_dump", {}, "face_grise", 21.2, 22.8, nom="DUMP"), levier=F.levier_train, ram=F.ram_air, casque=F.casque, frein=F.frein, statique=F.statique)
def tri(p):
    V = np.asarray(p.v, float); T = [(f[0], f[i], f[i + 1]) for f in p.f for i in range(1, len(f) - 1)]; return V, np.array(T)
def essai(p, dist=.03, n=3000):
    V, T = tri(p); N = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); S = np.linalg.norm(N, axis=1); N = N / np.maximum(S, 1e-12)[:, None]; g = np.random.default_rng(2); q = np.concatenate([np.arange(len(T)), g.choice(len(T), n, p=S / S.sum())]); w = g.dirichlet((2, 2, 2), len(q)); Pp = np.einsum("nk,nkc->nc", w, V[T[q]]); key = np.round(V * 1000).astype(int); vs = [set(map(tuple, key[t])) for t in T]; out = {}
    A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    for a, x in zip(q, Pp):
        dp = ((x - A) * N).sum(1); par = np.abs(N @ N[a]) > .995; k = np.where((np.abs(dp) < dist) & par)[0]
        for j in k:
            if j == a or len(vs[a] & vs[j]) >= 2: continue
            y = x - dp[j] * N[j]; d = [np.dot(np.cross(Q - O, y - O), N[j]) / (np.linalg.norm(Q - O) + 1e-12) for O, Q in ((A[j], B[j]), (B[j], C[j]), (C[j], A[j]))]
            if min(d) > -dist * .7: out.setdefault((min(a, j), max(a, j)), []).append(x)
    return V, T, N, out
for nom in noms:
    f = fam[nom]()
    for qual, dico in (("bas", f.bas), ("haut", f.haut)):
        for part, p in (dico or {}).items():
            if p is None or not len(p.f): continue
            if qual == "haut": continue
            V, T, N, o = essai(p); print(nom, qual, part, len(T), "triangles ; paires confondues", len(o))
            for (a, j), L in sorted(o.items(), key=lambda z: -len(z[1]))[:8]: x = np.mean(L, 0); print("    en (%.2f %.2f %.2f) %d points, normales (%.1f %.1f %.1f) (%.1f %.1f %.1f) aires %.3f %.3f" % (*x, len(L), *N[a], *N[j], *[np.linalg.norm(np.cross(V[T[k, 1]] - V[T[k, 0]], V[T[k, 2]] - V[T[k, 0]])) / 2 for k in (a, j)]))
