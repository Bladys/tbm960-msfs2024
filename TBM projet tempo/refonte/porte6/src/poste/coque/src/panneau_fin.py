# -*- coding: utf-8 -*-
"""panneau_fin.py : copie figee (26/12, 12 h 45) de panneau_ et de ses aides dans pieces6_porte.py, qui est en cours de changement ; seule difference : les trous recoivent un chant de `chant_trous` mm."""
import math, numpy as np, peau as K
RET = 10.0
IN = 25.4
def _n(v): v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-15)
def stations_(c, pas_mm):
    """stations d'un contour ; petit trou (moins de 260 mm de tour) : 7,5 degres au lieu de 3,8, fleche sous 0,03 mm"""
    return c.stations(pas_mm, 7.5) if c.ferme and c.longueur_mm < 260 else c.stations(pas_mm)
def panneau_(ext, trous=(), bord_mm=2.5, garde_mm=1.0, retombee_mm=RET, pas_mm=30.0, pas_trous=None, maille_mm=(45., 60.), relief=None, tol_mm=.35, tol_deg=8.0, tours=5, cache=None, grille=None, chant_trous=3.0):
    """K.panneau, plus un raffinement : une arete se coupe tant que la surface vraie (relief compris) s'en ecarte de tol_mm ou que sa normale s'ecarte de tol_deg de l'interpolee. Plat : grandes mailles ; relief : petites. Trous a bord vif, sans chant. cache(q) : zone couverte par une autre piece, pas raffinee puis retiree. grille : (aller, retour, iso) : carte deformee ou la grille suit le relief, et iso(q) : zone ou les mailles restent trapues."""
    ext = K.C(ext); q0 = ext.q.mean(0); D = []
    for i, (c, s, b, h) in enumerate([(ext, 1, bord_mm, retombee_mm)] + [(K.C(t), -1, 0, chant_trous) for t in trous]): R, ch = K._rangs(b, h, garde_mm, 3); D.append(K._boucle(c, s, pas_mm if i == 0 or not pas_trous else pas_trous[i - 1], R, ch, relief, q0, 0.0, stations_(c, pas_mm if i == 0 or not pas_trous else pas_trous[i - 1])))
    al, re, iso = grille or (lambda q: q, lambda q: q, lambda q: np.ones(len(q), bool)); X, F = K.remplit([al(d[0]) for d in D], maille_mm); X = np.r_[np.concatenate([d[0] for d in D]), re(X[sum(len(d[0]) for d in D):])]; nb = [len(d[0]) for d in D]; ni = sum(nb); F = np.r_[F[:, :3], F[F[:, 3] >= 0][:, [0, 2, 3]]]; o = np.r_[0, np.cumsum(nb)]; P, N = K._pose(X, 0.0, relief)
    fixes = {tuple(sorted((o[k] + i, o[k] + (i + 1) % nb[k]))) for k in range(len(nb)) for i in range(nb[k])}
    for _ in range(tours if relief else 2):
        E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); U, iv = np.unique(E, axis=0, return_inverse=True); iv = iv.reshape(3, -1).T; lib = np.array([tuple(e) not in fixes for e in U.tolist()]); M = (X[U[:, 0]] + X[U[:, 1]]) / 2; Pm, Nm = K._pose(M, 0.0, relief); L = np.linalg.norm(P[U[:, 0]] - P[U[:, 1]], axis=1) * IN
        e = np.linalg.norm(Pm - (P[U[:, 0]] + P[U[:, 1]]) / 2, axis=1) * IN; a = np.degrees(np.arccos(np.clip((Nm * _n(N[U[:, 0]] + N[U[:, 1]])).sum(1), -1, 1))); k = lib & (((e > tol_mm) & (L > 5)) | ((a > tol_deg) & (L > 7))); k &= ~cache(M) if cache else True
        if not k.any(): break
        lg = iv[np.arange(len(F)), (L * (1 + 1e-7 * np.arange(len(L))))[iv].argmax(1)]
        while True:                                                                   # la plus longue arete d'un triangle touche se coupe aussi : pas d'eclats
            b = lib[lg] & k[iv].any(1) & ~k[lg] & iso(X[F].mean(1))
            if not b.any(): break
            k[lg[b]] = True
        nu = np.where(k, len(X) + np.cumsum(k) - 1, -1); X, P, N = np.r_[X, M[k]], np.r_[P, Pm[k]], np.r_[N, Nm[k]]; G = []; mi = nu[iv]; nk = (mi >= 0).sum(1); G.append(F[nk == 0])
        f, m = F[nk == 3], mi[nk == 3]; G += [np.stack(x, 1) for x in ((f[:, 0], m[:, 0], m[:, 2]), (f[:, 1], m[:, 1], m[:, 0]), (f[:, 2], m[:, 2], m[:, 1]), (m[:, 0], m[:, 1], m[:, 2]))]
        for t in range(3):
            g = (nk == 1) & (mi[:, t] >= 0); f = np.roll(F[g], -t, 1); m = mi[g, t]; G += [np.stack([f[:, 0], m, f[:, 2]], 1), np.stack([m, f[:, 1], f[:, 2]], 1)]
            g = (nk == 2) & (mi[:, t] < 0); f = np.roll(F[g], -t, 1); m1, m2 = mi[g, (t + 1) % 3], mi[g, (t + 2) % 3]; c = np.linalg.norm(P[f[:, 0]] - P[m1], axis=1) < np.linalg.norm(P[f[:, 1]] - P[m2], axis=1); G.append(np.stack([m1, f[:, 2], m2], 1)); G += [np.where(c[:, None], np.stack([f[:, 0], f[:, 1], m1], 1), np.stack([f[:, 0], f[:, 1], m2], 1)), np.where(c[:, None], np.stack([f[:, 0], m1, m2], 1), np.stack([f[:, 1], m1, m2], 1))]
        F = np.concatenate(G).astype(int)
    if relief: F = _bascule(F, P, N, fixes)
    if cache: F = F[~cache(X)[F].all(1)]
    V, NN, UU, Fa, dec = [P[ni:]], [N[ni:]], [K.uv(X[ni:], q0)], [], [len(P) - ni]
    for d in D: V.append(d[1]); NN.append(d[2]); UU.append(d[3]); Fa.append(d[4] + dec[-1]); dec.append(dec[-1] + len(d[1]))
    co = np.concatenate([dec[i] + np.arange(nb[i]) for i in range(len(D))] + [np.arange(len(P) - ni)]); G = np.c_[co[F], np.full(len(F), -1)]; return K.detend(Maille(np.concatenate(V), np.concatenate(NN), np.r_[G, np.concatenate(Fa)], np.concatenate(UU)))


def _bascule(F, P, N, fixes, tours=6):
    """bascule l'arete commune de deux triangles quand cela rapproche leurs faces des normales de la surface : enleve les eclats au bord des bossages"""
    F = F.copy()
    def ac(f): g = _n(np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]])); return float((N[f] @ g).min())
    G = _n(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])); A = (N[F] * G[:, None]).sum(2).min(1); E = {}
    for i, t in enumerate(F.tolist()):
        for k in range(3): E[(t[k], t[(k + 1) % 3])] = i
    for _ in range(tours):
        n = 0
        for i in np.flatnonzero(A < .90):
            t = F[i].tolist(); m = None
            for k in range(3):
                a, b, c = t[k], t[(k + 1) % 3], t[(k + 2) % 3]; j = E.get((b, a))
                if j is None or (min(a, b), max(a, b)) in fixes: continue
                u = F[j].tolist(); d = next(x for x in u if x not in (a, b)); f, g = np.array([c, a, d]), np.array([d, b, c]); q = min(ac(f), ac(g))
                if q > min(A[i], A[j]) + .02 and (m is None or q > m[0]) and (c, d) not in E and (d, c) not in E: m = (q, j, f, g, a, b)
            if m is None: continue
            q, j, f, g, a, b = m
            for w in (i, j):
                x = F[w].tolist()
                for k in range(3): E.pop((x[k], x[(k + 1) % 3]), None)
            F[i], F[j] = f, g; A[i], A[j] = ac(f), ac(g); n += 1
            for w in (i, j):
                x = F[w].tolist()
                for k in range(3): E[(x[k], x[(k + 1) % 3])] = w
        if not n: break
    return F
Maille = K.Maille
