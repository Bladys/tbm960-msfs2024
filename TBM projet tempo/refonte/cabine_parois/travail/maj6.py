B = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/cabine_parois/"
def rem(f, L):
    s = open(B + f, encoding="utf-8").read()
    for a, b in L: assert s.count(a) == 1, (f, s.count(a), a[:90]); s = s.replace(a, b)
    compile(s, f, "exec"); open(B + f, "w", encoding="utf-8", newline="\n").write(s)
f = B + "src/pieces_fus_cabine_parois.py"; s = open(f, encoding="utf-8").read(); i = s.index("def _arche(p):"); j = s.index("# ================================================================== assemblage")
s = s[:i] + '''def _arche(p):
    """section de l'arche, de l'avant vers l'arriere, (a, d) : pied et gorge douce, nervure arrondie de 24 mm qui avance de 10 mm, puis bandeau en retrait jusqu'au trait sombre du bout [P] Daher. p = (crete a, crete d, bandeau d, bout arriere a, pied a, pied d, bout arriere d)"""
    c, dc, db, f, a0, dp, dr = p; w = min(1.0, (c - f) / 3.12); s = min(1.0, (a0 - c) / .95); k = min(1.0, (db - dc) / .39)
    return [(a0, dp + .16), (a0, dp - .05), (a0 - .035 * s, dp - .10), (a0 - .26 * s, dp - .17), (c + .56 * s, dp + .45 * (dc - dp)), (c + .47 * s, dc + .24 * k), (c + .34 * s, dc + .090 * k), (c + .14 * s, dc + .012 * k), (c - .10 * w, dc + .006 * k), (c - .28 * w, dc + .072 * k), (c - .39 * w, dc + .20 * k),
            (c - .425 * w, db + .02), (c - .48 * w, db), (f + .14 * w, db), (f + .035 * w, db + .014), (f, db + .06), (f, dr)]


def arche():
    """arche du cadre C13bis [P] N960MR, Daher : de la tablette au bord du panneau central a droite, du bord du panneau a la crete de l'encadrement de porte a gauche ; sa nervure est coupee net au ras du ruban lumineux, qui passe devant elle"""
    A = Amas(); R, D, a0 = -239.30, -242.42, np.array([-240.0]); de_x = lambda x: float(np.asarray(S.theta_x(np.array([x]), a0)).reshape(-1)[0]); F_, U = (D, -238.35, -2.60, -3.02), (R, -2.90, -2.88, D, -238.35, -2.60, -2.86)
    haut = [(13.4, (R, -3.72, -3.33) + F_), (12.2, (R, -3.70, -3.31) + F_), (11.0, (R, -3.62, -3.23) + F_), (10.2, (R, -3.52, -3.13) + F_), (9.98, (R, -2.97, -2.94, D, -238.35, -2.60, -2.90)), (8.0, U)]          # (|x| de la peau, section)
    gauche = [(19.9, (-240.45, -3.02, -2.86, -241.30, -240.05, -2.86, -2.5)), (18.3, (-240.30, -3.50, -3.28, -241.80, -239.84, -2.84, -2.7)), (16.4, (-239.95, -3.70, -3.34, -242.15, -239.35, -2.80, -2.85)), (14.4, (-239.52, -3.74, -3.36, -242.40, -238.80, -2.76, -2.98)), (12.9, (-239.32, -3.73, -3.33, D, -238.42, -2.66, -3.02))] + haut[1:]
    coupe = lambda x, t: tuple(float(np.interp(-x, [-q[0] for q in t], [q[1][i] for q in t])) for i in range(7)); fin = [12.2, 11.6, 11.0, 10.2, 9.98, 8.0]
    dr = [(float(np.asarray(S.theta_y(np.array([v]), a0, D_)).reshape(-1)[0]), (R, -3.72, -3.33, D, -238.35, -2.60, float(min(-2.2, max(-3.02, CA.d_soute(v, -243.0) + .12))))) for v in np.linspace(9.9, 24.0, 12)]; x0 = abs(float(np.asarray(S.point(np.array([dr[-1][0]]), a0, 0.0)).reshape(-1)[0]))
    dr += [(de_x(-x), coupe(x, haut)) for x in np.r_[np.linspace(x0, 12.9, 9)[1:], fin]]; ga = [(de_x(x), coupe(x, gauche)) for x in np.r_[np.linspace(19.9, 12.9, 10), fin]]
    for Q in (dr, ga): P = np.array([_arche(q) for _, q in Q]); m, n, _ = P.shape; rayures(A, np.asarray(S.point(np.repeat([q[0] for q in Q], n), P[..., 0].ravel(), P[..., 1].ravel())).reshape(m, n, 3), SABLE, 42, axe)
    return A


COUPELLE = (13.70, -240.88, {G_: -3.36, D_: -3.33})          # centre (|x| reel, a) et profondeur du bandeau de l'arche a cet endroit ; y 26,5 [M] N960MR
BOUT = np.array([13.45, 26.50, -240.35])                      # bout de la tige qui tient l'anneau du filet : constante COUPE de `pieces_fus_cabine_meubles.py`


def coupelles():
    """coupelles claires ou s'accroche la sangle haute du filet, sur le bandeau de l'arche, juste derriere sa nervure [P] Daher, [M] N960MR : ovale de 107 x 56 mm qui epouse la courbe de l'arche, bourrelet rond et cuvette ; embase chromee ou arrive la tige de l'anneau"""
    p, q = Piece(), Piece(); x0, a0, D_c = COUPELLE; a = np.array([a0]); un = lambda P: np.asarray(P, float).reshape(-1, 3)
    for c in (G_, D_):
        d = D_c[c]; th = th_x(np.array([c * x0]), a, d); o, n = un(S.point(th, a, d))[0], -un(S.normale(th, a))[0]; M = X.repere(o, n, (0, 0, 1)); t = (un(S.point(th + 1e-3, a, d))[0] - o) / 1e-3; pas = 1 / float(t @ M[:3, 1])          # radians par pouce le long de l'arche
        r = revolution([(-.09, 1.0), (.045, 1.0), (.120, .965), (.165, .900), (.170, .845), (.135, .775), (.070, .66), (.045, .45), (.040, 0)], 36, SABLE); v = r.v.copy(); r.v = un(S.point(th[0] + 2.10 * v[:, 1] * pas, a0 + 1.10 * v[:, 0], d - v[:, 2])); p += r
        b = BOUT * [c, 1, 1]; h = float((b - o) @ n); q += revolution([(-.02, .335), (.060, .335), (.090, .305), (.095, .245), (max(h - .04, .14), .225), (max(h, .18), .19), (max(h, .18), 0)], 16, "inox").T(X.repere(b - h * n, n, (0, 0, 1)))
    return p, q


''' + s[j:]
s0 = s; compile(s, f, "exec"); open(f, "w", encoding="utf-8", newline="\n").write(s); k = s.index("def pieces():"); print(s[k:])
