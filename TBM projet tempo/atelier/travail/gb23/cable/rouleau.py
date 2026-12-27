# -*- coding: utf-8 -*-
"""Rouleau du cable 28 V dans le grand bac : equilibre des brins (flexion, poids, contacts entre brins, avec les parois et le fond). mm ; axes (x, h, a). Ecrit rouleau.pkl"""
from commun_cable import *
from scipy.optimize import minimize
D = 30.0; R = 15.0; EI = 330.0 ** 3
FOND_H = 479.4 + R + .5                                                          # dessus des stries du tapis de caoutchouc : 479,4 (module carrosserie)
BOULONS = np.array([(x, 474.0, a) for x in (-193.0, 193.0) for a in (-596.0, -372.0)])      # quatre tetes de boulon du fond, traitees comme des brins caches dessous
PENTE, MARGE = 83 / 79, 2 + R + .8
def pan(h): return 213 + (h - 475) * PENTE - MARGE * np.hypot(1, PENTE)          # pan incline : la marge se compte perpendiculairement a la tole, pas a l'horizontale
def mur(h): return np.minimum(pan(h), 296.0 - MARGE)                             # demi-largeur permise a l'axe
A0, A1 = -631 + 2 + R + .8, -284 - 2 - R - .8


def pas(P, l):
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(4, int(round(d[-1] / l))); return np.stack([np.interp(np.linspace(0, d[-1], n + 1), d, P[:, k]) for k in range(3)], 1)


def lisse_(P, l):
    from scipy.interpolate import CubicSpline
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1) ** .5)]; return pas(CubicSpline(d, P)(np.linspace(0, d[-1], 1500)), l)


def relache(X, autres, L=None, bouts=2, lateral=None, tours=3, murs=True, poids=1.0, saut=None):
    """X : points ; les « bouts » premiers et derniers points sont fixes ; autres : points des brins fixes ; L : longueur voulue"""
    X = np.asarray(X, float).copy(); n = len(X); l0 = np.linalg.norm(np.diff(X, axis=0), axis=1).mean() if L is None else L / (n - 1); ks = 40 * EI / l0 ** 3 + 3000; kb = EI / l0; kc = 4000.0; b0, b1 = bouts if isinstance(bouts, tuple) else (bouts, bouts); lib = np.arange(b0, n - b1); saut = saut or int(np.ceil(2.2 * D / l0)); I, J = np.triu_indices(n, saut); B = np.asarray(autres, float).reshape(-1, 3) if len(autres) else np.zeros((0, 3))

    def f(q):
        Y = X.copy(); Y[lib] = q.reshape(-1, 3); g = np.zeros_like(Y); e = np.diff(Y, axis=0); l = np.linalg.norm(e, axis=1); t = e / l[:, None]; E = .5 * ks * ((l - l0) ** 2).sum(); z = ks * (l - l0)[:, None] * t; g[1:] += z; g[:-1] -= z
        d = np.diff(t, axis=0); E += .5 * kb * (d ** 2).sum(); gt = np.zeros_like(t); gt[1:] += kb * d; gt[:-1] -= kb * d; gt = (gt - (gt * t).sum(1)[:, None] * t) / l[:, None]; g[1:] += gt; g[:-1] -= gt
        E += poids * l0 * Y[:, 1].sum(); g[:, 1] += poids * l0
        if lateral is not None: E -= l0 * (Y @ lateral).sum(); g -= l0 * np.asarray(lateral)
        if murs:
            p = np.minimum(Y[:, 1] - FOND_H, 0); E += .5 * kc * (p ** 2).sum(); g[:, 1] += kc * p; m = mur(Y[:, 1]); p = np.maximum(np.abs(Y[:, 0]) - m, 0); E += .5 * kc * (p ** 2).sum(); g[:, 0] += kc * p * np.sign(Y[:, 0]); g[:, 1] -= kc * p * np.where(pan(Y[:, 1]) < 296.0 - MARGE, PENTE, 0)
            for s, a in ((1, A0), (-1, A1)): p = np.minimum(s * (Y[:, 2] - a), 0); E += .5 * kc * (p ** 2).sum(); g[:, 2] += s * kc * p
        v = Y[I] - Y[J]; r = np.linalg.norm(v, axis=1); k = np.nonzero(r < D + .3)[0]; p = r[k] - D - .3; E += .5 * kc * (p ** 2).sum(); w = (kc * p / np.maximum(r[k], 1e-6))[:, None] * v[k]; np.add.at(g, I[k], w); np.add.at(g, J[k], -w)
        if len(B):
            v = Y[:, None] - B[None]; r = np.sqrt((v ** 2).sum(2)); a, b = np.nonzero(r < D + .3); p = r[a, b] - D - .3; E += .5 * kc * (p ** 2).sum(); w = (kc * p / np.maximum(r[a, b], 1e-6))[:, None] * v[a, b]; np.add.at(g, a, w)
        return E, g[lib].ravel()
    for _ in range(tours): m = minimize(f, X[lib].ravel(), jac=True, method="L-BFGS-B", options=dict(maxiter=3000, maxfun=6000, maxcor=40, ftol=1e-13, gtol=1e-5)); X[lib] = m.x.reshape(-1, 3)
    return X


def mesure(nom, X, autres=()):
    e = np.diff(X, axis=0); l = np.linalg.norm(e, axis=1); t = e / l[:, None]; a = np.arccos(np.clip((t[1:] * t[:-1]).sum(1), -1, 1)); r = (l[1:] + l[:-1]) / 2 / np.maximum(a, 1e-6); I, J = np.triu_indices(len(X), int(np.ceil(2.5 * D / l.mean()))); c = np.linalg.norm(X[I] - X[J], axis=1).min() if len(I) else 999; o = np.linalg.norm(X[:, None] - np.vstack(autres)[None], axis=2).min() if len(autres) else 999
    print("%-10s long %5.0f mm  rayon min %4.0f (h %.0f)  soi %5.1f  autres %5.1f  h %.0f a %.0f  a %.0f a %.0f  |x| %.0f" % (nom, l.sum(), r.min(), X[r.argmin() + 1, 1], c, o, X[:, 1].min(), X[:, 1].max(), X[:, 2].min(), X[:, 2].max(), np.abs(X[:, 0]).max()))


P1, P2, P3, P4 = (-180., -588.), (48., -592.), (100., -338.), (-135., -332.); SINK, REC = 40.0, 4.0
H_U = 496.0; R_U = np.hypot(P3[0] - P2[0], P3[1] - P2[1]) / 2; H_X = 553.0; R_X = 105.0
BAS = {1: H_U + 100.0, 2: H_U + R_U, 3: H_U + R_U, 4: H_X + R_X}                    # bas des parties droites verticales
HAUT = {k: b + SINK + 2 * REC for k, b in BAS.items()}; HAUT[1] = max(HAUT[1], 660.0)      # haut des montees fixes
MOB = {k: h - REC for k, h in HAUT.items()}                                       # bas des jambes mobiles au repos

if __name__ == "__main__":
    # ---- brin U, entre les deux arches ; brin X, vers le passe-cable
    c = (np.array(P2) + np.array(P3)) / 2; u = (np.array(P3) - np.array(P2)) / (2 * R_U); t = np.linspace(0, np.pi, 26); U = np.array([(c[0] - u[0] * R_U * np.cos(k), H_U + R_U - R_U * np.sin(k), c[1] - u[1] * R_U * np.cos(k)) for k in t]); U = np.vstack([[(P2[0], h, P2[1]) for h in np.linspace(HAUT[2], BAS[2], 5)[:-1]], U, [(P3[0], h, P3[1]) for h in np.linspace(BAS[3], HAUT[3], 5)[1:]]])
    k = np.linspace(0, np.pi / 2, 12); X = np.vstack([[(P4[0], h, P4[1]) for h in np.linspace(HAUT[4], BAS[4], 5)[:-1]], [(P4[0], H_X + R_X - R_X * np.sin(q), P4[1] - R_X + R_X * np.cos(q)) for q in k], [(P4[0], H_X, a) for a in np.linspace(P4[1] - R_X, -631 + 25.4 * 2.2 - 12, 8)[1:]]])
    U, X = pas(U, 12), pas(X, 12)
    # ---- brin A : du presse-etoupe de la paroi avant, le long de la paroi droite, deux tours au fond, montee
    A = [(-100, 526, -286), (-100, 526, -300), (-110, 527, -335), (-150, 529, -385), (-198, 528, -435), (-222, 520, -500), (-208, 506, -565), (-155, 497, -603), (-95, 496, -610), (0, 496, -611), (90, 496, -604), (165, 496, -574), (205, 496, -515), (214, 496, -440), (202, 496, -365), (140, 496, -318), (50, 496, -304), (-50, 496, -304), (-140, 496, -318), (-200, 496, -370), (-212, 496, -450), (-190, 496, -525), (-130, 496, -568), (-40, 496, -578), (60, 496, -575), (135, 496, -552), (175, 496, -490), (178, 496, -430), (160, 496, -375), (110, 496, -342), (30, 496, -336), (-60, 496, -336), (-130, 496, -350), (-172, 496, -400), (-180, 496, -450), (-180, 497, -488)]      # du presse-etoupe de la paroi avant, le long de la paroi droite, deux tours au fond, montee
    m = [(P1[0], H_U + 100 - 100 * np.cos(q), -488 - 100 * np.sin(q)) for q in np.linspace(0, np.pi / 2, 7)[1:]] + [(P1[0], h, P1[1]) for h in np.linspace(BAS[1], HAUT[1], 5)[1:]]; A = np.vstack([lisse_(A, 20), m]); A = pas(A, 20); B = np.vstack([U, X, BOULONS]); mesure("A depart", A, [B])
    for kk in range(3): A = relache(A, B, bouts=(3, 11))
    mesure("A", A, [B])
    # ---- arches
    arches = []
    for (p, q, hp, hq, L, lat) in ((P1, P2, MOB[1], MOB[2], None, np.array([0, 0, -5.])), (P3, P4, MOB[3], MOB[4], None, np.array([0, 0, -9.]))):
        s = np.hypot(q[0] - p[0], q[1] - p[1]); top = max(hp, hq) + SINK + REC; Rr = s / 2; c = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); w = ((q[0] - p[0]) / s, (q[1] - p[1]) / s); arc = [(c[0] - w[0] * Rr * np.cos(k), top + .86 * Rr * np.sin(k), c[1] - w[1] * Rr * np.cos(k)) for k in np.linspace(0, np.pi, 22)]
        Y = pas(np.vstack([[(p[0], h, p[1]) for h in np.linspace(hp, top, 5)[:-1]], arc, [(q[0], h, q[1]) for h in np.linspace(top, hq, 5)[1:]]]), 12); Y = relache(Y, [], bouts=5, lateral=lat); arches.append(Y)
    mesure("arche 1", arches[0], [arches[1]]); mesure("arche 2", arches[1], [arches[0]]); mesure("U", U, [X]); mesure("X", X)
    for e, n in ((0, "repos"), (SINK, "enfonce")): print(n, "arches / fixes :", [round(float(np.linalg.norm((Y - [0, e, 0])[:, None][3:-3] - np.vstack([A[:-6], U[6:-6], X[6:]])[None], axis=2).min()), 1) for Y in arches])
    pickle.dump(dict(A=A, U=U, X=X, arches=arches, BAS=BAS, HAUT=HAUT, MOB=MOB), open(T + "rouleau.pkl", "wb")); print("BAS", BAS, "HAUT", HAUT, "MOB", MOB)
    f = T.replace("travail/gb23/cable/", "gb23/") + "mouv_gb23_cable.npz"; Q = dict(np.load(f)); Q.update(rouleau_a=A / G.IN, rouleau_u=U / G.IN, rouleau_x=X / G.IN, arche_1=arches[0] / G.IN, arche_2=arches[1] / G.IN); np.savez_compressed(f, **Q); print("range dans", f)
