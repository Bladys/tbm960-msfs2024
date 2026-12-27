# -*- coding: utf-8 -*-
"""verifie_tablette.py : la tablette rangee, puis pendant sa sortie, contre le logement et la tole (travail/tablette.npz, ecrit par tablette.py). Triangles qui se croisent et jeu le plus petit."""
import sys
sys.dont_write_bytecode = True
import essai as ES, construit as CN, numpy as np
CN.HAUTES = False; CN.construit(); Bi = np.linalg.inv(CN.B.M()); z = np.load(CN.Z + "travail/tablette.npz"); NOMS = ("DRO_012", "DRO_012_FIXE", "PLANCHE_BANDEAU", "PLANCHE_DESSOUS", "PLANCHE_DESSOUS_JOINTS", "PLANCHE_STRUCTURE", "PLANCHE_STRUCTURE_JOINTS", "DRO_001", "CEN_GMC711", "CEN_026")


def tri(o): V = o.piece.v @ o.M[:3, :3].T + o.M[:3, 3]; V = V @ Bi[:3, :3].T + Bi[:3, 3]; return V[np.array([(f[0], f[k], f[k + 1]) for f in o.piece.f for k in range(1, len(f) - 1)])]


def croise(A, B):
    """Nombre de paires de triangles (A, B) qui se croisent : une arete de l'un traverse l'autre."""
    la, ha, lb, hb = A.min(1), A.max(1), B.min(1), B.max(1); n = 0; P = []
    for i in range(0, len(A), 200):
        q = np.where(((la[i:i + 200, None] <= hb[None]) & (ha[i:i + 200, None] >= lb[None])).all(2)); P.append(np.stack([q[0] + i, q[1]], 1))
    P = np.vstack(P)
    if not len(P): return 0
    X = np.zeros(len(P), bool)
    for S, T in ((A[P[:, 0]], B[P[:, 1]]), (B[P[:, 1]], A[P[:, 0]])):
        for k in range(3):
            o, d = S[:, k], S[:, (k + 1) % 3] - S[:, k]; e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; h = np.cross(d, e2); a = (e1 * h).sum(1); ok = np.abs(a) > 1e-9; f = np.where(ok, 1 / np.where(ok, a, 1), 0); s = o - T[:, 0]; u = f * (s * h).sum(1); q = np.cross(s, e1); v = f * (d * q).sum(1); t = f * (e2 * q).sum(1); X |= ok & (u > 1e-6) & (v > 1e-6) & (u + v < 1 - 1e-6) & (t > 1e-6) & (t < 1 - 1e-6)
    return int(X.sum())


def jeu(A, B, n=6000):
    """Distance la plus petite entre des points semes sur A et les triangles de B proches."""
    g = np.random.default_rng(0); N = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1); q = g.choice(len(A), n, p=N / N.sum()); w = g.dirichlet((.6, .6, .6), n); P = np.einsum("nk,nkc->nc", w, A[q]); m = 1e9; r = None
    for i in range(0, len(P), 500):
        p = P[i:i + 500, None]; a, b, c = B[None, :, 0], B[None, :, 1], B[None, :, 2]; nn = np.cross(b - a, c - a); L = np.linalg.norm(nn, axis=2); nn = nn / np.maximum(L, 1e-12)[..., None]; h = ((p - a) * nn).sum(2); q = p - h[..., None] * nn; din = np.ones(h.shape, bool); D = np.full(h.shape, 1e9)
        for x, y in ((a, b), (b, c), (c, a)): e = y - x; din &= (np.cross(e, q - x) * nn).sum(2) >= 0; t = np.clip(((p - x) * e).sum(2) / np.maximum((e ** 2).sum(2), 1e-12), 0, 1); D = np.minimum(D, np.linalg.norm(p - x - t[..., None] * e, axis=2))
        D = np.where(din, np.abs(h), D); k = np.unravel_index(D.argmin(), D.shape)
        if D[k] < m: m = D[k]; r = P[i + k[0]]
    return m, r


T = {o.name: tri(o) for o in ES.OBJ if o.name in NOMS}; pire = 0
for j in range(21):
    C = z["corps_%02d_v" % j][z["corps_%02d_t" % j]]; t = float(z["temps"][j]); n = {k: croise(C, v) for k, v in T.items()}; pire += sum(n.values())
    if j in (0, 5, 10): m = {k: jeu(C, v, 1500) for k, v in T.items() if k.startswith(("DRO_012", "PLANCHE_BAN"))}; print("t %.2f s : croisements %s ; jeu (mm) %s" % (t, {k: v for k, v in n.items() if v} or "aucun", {k: (round(float(a), 2), np.round(b, 1).tolist()) for k, (a, b) in m.items()}))
    else: print("t %.2f s : croisements %s" % (t, {k: v for k, v in n.items() if v} or "aucun"))
L = np.vstack([z["TAB_LOGEMENT_0_v"][z["TAB_LOGEMENT_0_t"]]]); print("fourreau du modele de la tablette :", {k: croise(L, v) for k, v in T.items()}, "; jeu avec mon logement %.2f mm en %s" % (lambda q: (q[0], np.round(q[1], 1).tolist()))(jeu(L, T["DRO_012_FIXE"], 1500))); print("TOTAL croisements de la tablette :", pire)
