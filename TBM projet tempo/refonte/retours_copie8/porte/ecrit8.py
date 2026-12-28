f="refonte/porte6/src/pieces6_porte8.py"; t=open(f,encoding="utf-8").read()
a=t.index("ILOT = ["); b=t.index("R1, R2 = "); t=t[:a]+'''A_J, A_B = -124.7, -120.9                                                              # ou le dessus passe de l'accoudoir a l'ilot ; ou la joue commence a tourner vers l'avant de la porte
BORD_S = [(-124.15, 4.12), (-123.35, 4.26), (-122.5, 4.42), (-121.7, 4.74), (-121.1, 5.22), (-120.72, 5.85), (-120.36, 6.45)]          # bord en S de l'ilot (a, y), sur la plage contre la paroi
PLAGE = .27                                                                           # saillie de cette plage sur la paroi du creux (po)
R_BAGUE = 1.36                                                                        # l'ilot suit la bague de la bouche d'air a ce rayon (po)
'''+t[b:]
t=t.replace("TX = [(-142.6, .20), (-139, .16), (-134, .10), (-128.5, .10), (-126.3, .17), (-124.6, .31), (-123.3, .42), (-121, .46), (-118, .46), (-115, .46)]","TX = [(-142.6, .20), (-139, .16), (-134, .10), (-128.5, .10), (-126.3, .15), (-124.6, .25), (-123.3, .36), (-121, .44), (-118, .46), (-115, .46)]")
t=t.replace("def ilot(): return memo(\"il\", lambda: _courbe(ILOT))\n","")
a=t.index("# ------------------------------------------------------------------ relief du panneau"); b=t.index("def garniture_bas():")
t=t[:a]+'''# ------------------------------------------------------------------ ilot : reunion adoucie du dessus de l'accoudoir, d'une plage contre la paroi et du plan de la bouche d'air
def _axes():
    def f(): C, n, _ = PP.BUSE[1]; n = _n(n); m = _n(n + np.array([-.40, .92, 0.0])); u = _n(np.array([0, 0, 1.0]) - m[2] * m); return C, n, m, u, np.cross(m, u)
    return memo("axes", f)


def champ(X):
    """distance approchee (po) devant la surface de l'ilot, + cote cabine"""
    C, n, *_ = _axes(); x, y, a = X[..., 0], X[..., 1], X[..., 2]; s = x.shape; T = _pch(a.ravel(), TX).reshape(s); d1 = (y - y_dessus(x.ravel(), a.ravel()).reshape(s)) / np.sqrt(1 + T * T); d3 = _pch(a.ravel(), PP.XF).reshape(s) - PLAGE - x; return _smin(_smin(d1, d3, .42), (X - C) @ n, .85)


def surface(uv):
    """points et normales de l'ilot au-dessus des coordonnees (u, v) de son plan moyen"""
    C, n, m, u, v = _axes(); uv = np.asarray(uv, float); B0 = C + uv[:, :1] * u + uv[:, 1:] * v; lo, hi = np.full(len(uv), -5.0), np.full(len(uv), 5.0)
    for _ in range(34): t = (lo + hi) / 2; g = champ(B0 + t[:, None] * m) > 0; hi = np.where(g, t, hi); lo = np.where(g, lo, t)
    X = B0 + ((lo + hi) / 2)[:, None] * m; h = .01; G = np.stack([champ(X + h * e) - champ(X - h * e) for e in np.eye(3)], 1); return X, _n(G)
def uv_(X): C, n, m, u, v = _axes(); D = np.atleast_2d(X) - C; return np.stack([D @ u, D @ v], 1)
def sur_dessus(x, a): return np.stack([np.asarray(x, float), y_dessus(x, a), np.asarray(a, float)], 1)


def _lisse(P, n=600, s=5):
    """courbe ouverte lisse par des points, au pas constant ; bouts tenus"""
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1) ** .5)]; T = np.stack([PP._pch(np.linspace(0, d[-1], 4 * n), list(zip(d, P[:, k]))) for k in range(P.shape[1])], 1)
    for _ in range(2): l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(T, axis=0), axis=1))]; T = np.stack([np.interp(np.linspace(0, l[-1], n), l, T[:, k]) for k in range(P.shape[1])], 1); w = np.exp(-.5 * (np.arange(-3 * s, 3 * s + 1) / s) ** 2); w /= w.sum(); E = np.r_[2 * T[0] - T[3 * s:0:-1], T, 2 * T[-1] - T[-2:-3 * s - 2:-1]]; T = np.stack([np.convolve(E[:, k], w, "valid") for k in range(P.shape[1])], 1)
    return T


def contour_ilot():
    """bord de l'ilot dans son plan moyen, de la fin de l'arete droite (A_B) au pied du S, en passant par-dessus la bouche ; (points uv, indice du haut de la bague)"""
    def f():
        C, n, *_ = _axes(); h = _n(np.cross([0, 1.0, 0], n)); up = np.cross(n, h); up = up * np.sign(up[1]); h = h * np.sign(h[2]); r = R_BAGUE
        A = np.array([A_B, A_B + .25]); D = sur_dessus(_xe(A) + R1, A); arc = [C + r * (math.cos(w) * h + math.sin(w) * up) for w in np.radians([-28, 0, 25, 50, 75, 100, 125, 146])]; S_ = [np.array([_pch(a, PP.XF) - PLAGE, y, a]) for a, y in BORD_S[::-1]]
        e = sur_dessus(np.array([_pch(A_J + .02, PP.XF) + .05]), np.array([A_J + .02])); U = _lisse(np.concatenate([uv_(D), uv_(np.array(arc)), uv_(np.array(S_)), uv_(e)])); return U
    return memo("ci", f)


# ------------------------------------------------------------------ relief du panneau (sans l'ilot, qui est pose dessus)
def relief(q):
    q = K._q(q); P = K.point(q); y, a = P[:, 1], P[:, 2]; d = -K.C("porte_pilote").proche(q)[1]; dc = (K._y_ceinture(a) - y) * IN; xf = _pch(a, PP.XF); yl = y_dessus(xf, a); garde = _s(y, _pch(a, YB) + .45, _pch(a, YB) + 1.0)
    b = PP.e_x(q, xf, 1) * _s(dc, 4, np.interp(a, [-128, -121], [58, 38])) * _s(d, 12, 66) * _s(y, _pch(a, YB) + .55, _pch(a, YT) - .30); t = np.clip((y - yl) / .46, 0, 1); return b + _s(d, 6, 26) * garde * 7.0 * (1 - t) ** 2 * _s(-a, 122.5, 124.2)


def fin(q): P = K.point(q); y, a = P[:, 1], P[:, 2]; yl = y_dessus(_pch(a, PP.XF), a); return np.where((y > yl - .1) & (y < yl + .5) & (a < -122), .6, 1.0)


def cache(q):
    """panneau enferme dans l'accoudoir ou sous l'ilot"""
    P = K.point(q); y, a = P[:, 1], P[:, 2]; s = (a > -139.3) & (a < -119.5) & (y > _pch(a, YB) + .18) & (y < _pch(a, YT) - .45); g = np.flatnonzero((a > -123.5) & (a < -117.0) & (y > 1.6) & (y < 7.4) & ~s)
    if len(g):
        X = K._pose(K._q(q)[g], 0.0, relief)[0]; U = uv_(X); C_ = np.r_[contour_ilot(), uv_(sur_dessus(np.array([21.6, 21.2]), np.array([-124.5, -122.0])))]; x1, y1 = C_.T; x2, y2 = np.roll(C_, -1, 0).T; k = (y1[None] > U[:, 1:]) != (y2[None] > U[:, 1:]); xi = x1 + (U[:, 1:] - y1) * (x2 - x1) / np.where(y2 == y1, 1, y2 - y1); ins = (k & (U[:, :1] < xi)).sum(1) % 2 == 1
        ds = np.sqrt(((U[:, None] - C_[None]) ** 2).sum(2)).min(1); s[g] = ins & (ds > .30) & (champ(X) < -.22)
    return s


'''+t[b:]
t=t.replace('''po = ouverture(); g = PP.trou_buse(1); V = PP.places_voyants()[3:]''','''po = ouverture(); V = PP.places_voyants()[3:]''').replace("[po, g[0]] + vo, pas_mm=30, pas_trous=[9, 8, 5]","[po] + vo, pas_mm=30, pas_trous=[9, 5]").replace(" + PP.fond_buse(g, relief) + PP.voyants"," + PP.voyants")
a=t.index("def accoudoir():"); b=t.index("def trait_pied(")
t=t[:a]+'''W_ = np.array([90, 74, 58, 42, 26, 10, -6, -20.0]); NR = len(W_)                      # rangs du rouleau


def section(A):
    """joue de l'accoudoir aux stations A : rouleau (NR rangs), filet (4), joue (3), bord bas (3), dessous (2) ; (20, n, 3)"""
    r1 = np.where(A < FENTE_A, .62, R1); xe = _xe(A); yb = _pch(A, YB); xs = K.point(K.flanc(_pch(A, YT) - .4, A, 1))[:, 0]; fi = xe + r1; y0 = _pch(A, YT) + _pch(A, TX) * (r1 - R1); yc, xc = y0 - r1, xe + r1; p = np.arctan(_pch(A, TX)); R = []; g = np.where(A < FENTE_A, 0.0, _s(-A, -A_B * 1 + .1, -A_B + 1.4) * .75 + .25)
    for w in W_: t = np.radians(w) + p * _s(w, 40, 90); R.append(np.stack([xc - r1 * np.cos(t), yc + r1 * np.sin(t), A], 1))
    e = np.radians(-20); xg, yg = xc - r1 * math.cos(e), yc + r1 * math.sin(e); xj = xe + r1 * .10 + .022 * g
    R += [np.stack([xg + .034 * g + .002, yg - .018, A], 1), np.stack([xg + .038 * g + .004, yg - .038, A], 1), np.stack([xj + .010 * g, yg - .060, A], 1), np.stack([xj, yg - .085, A], 1)]; h = np.maximum((yg - .085) - (yb + R2), .02); xk = xj + .10 * np.clip(h, 0, 2) / 2
    for f in (.3, .65, 1): R.append(np.stack([xj + (xk - xj) * f - .012 * math.sin(math.pi * f), yg - .085 - h * f, A], 1))
    for w in np.radians([30, 60, 90]): R.append(np.stack([xk + R2 - R2 * np.cos(w), yg - .085 - h - R2 * np.sin(w), A], 1))
    yy = yg - .085 - h - R2; xd = np.maximum(xs + .30, xk + R2 + .1); return np.stack(R + [np.stack([(xk + R2 + xd) / 2, yy + .01, A], 1), np.stack([xd, yy + .02, A], 1)])


def _tourne():
    """la joue apres A_B : elle tourne avec le bord de l'ilot, monte a droite de la bouche d'air, passe dessus et finit en bord en S ; (20, n, 3), normales du premier rang"""
    U = contour_ilot(); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(U, axis=0), axis=1))]; n = 78; U = np.stack([np.interp(np.linspace(0, l[-1], n), l, U[:, k]) for k in (0, 1)], 1); X, N = surface(U); s = np.linspace(0, 1, n); T = _n(np.cross(np.gradient(X, axis=0), N)); C, nb, *_ = _axes(); ce = X.mean(0); T = T * np.sign(((X - ce) * T).sum(1).mean())
    h = _n(np.cross([0, 1.0, 0], nb)); h = h * np.sign(h[2]); ie = int(np.argmax((X - C) @ h)); se = s[ie]; r = np.interp(s, [0, se * .8, se * 1.35, 1], [R1, .24, .17, .15]); f0 = np.radians(110) + math.atan(float(_pch(A_B, TX))); f1 = math.radians(94); w = 1 - _s(s, 0, se * .7); R = []
    a_ = np.array([math.radians(90 - q) + (f0 - math.radians(110)) * (1 - float(_s(q, 40, 90))) for q in W_]); an = a_[:, None] * w + (f1 * np.linspace(0, 1, NR))[:, None] * (1 - w); R = [X + T * (r * np.sin(q))[:, None] + N * (r * (np.cos(q) - 1))[:, None] for q in an]; Xr = R[-1]; q = an[-1]; D = T * np.cos(q)[:, None] - N * np.sin(q)[:, None]
    lim = lambda y: np.interp(y, [1.6, 4.5, 7.3, 9], [-116.42, -116.12, -115.85, -115.7]); F = np.zeros_like(X)          # pied : la ou la ligne qui descend du bord touche le panneau, sans passer le bord avant de la porte
    L = np.linspace(.02, 4.2, 70); Z = Xr[None] + D[None] * L[:, None, None]; qz, ez = K.vers_carte(Z.reshape(-1, 3))[:2]; G = (np.ravel(ez) - relief(qz)).reshape(len(L), n)
    for i in range(n):
        k = np.flatnonzero((G[:, i] < -1.0) | (Z[:, i, 2] > lim(Z[:, i, 1]))); F[i] = Z[k[0] if len(k) else -1, i]
    ch = [(0, -120.9, 1.22, 25.0), (.25, -119.4, 1.36, 23.0), (.46, -118.0, 1.50, 15.0), (.60, -117.0, 1.66, 5.0), (.68, -116.55, 2.0, 1.0), (.80, -116.35, 3.0, 0), (.93, -116.25, 4.1, 0)]; j = np.flatnonzero(s < se); z = s[j] / se; Fe = K.vers_carte(F[ie:ie + 1])[0]; P3 = np.array([K.point(K.flanc(np.array([y]), np.array([a]), 1), e)[0] for _, a, y, e in ch] + [F[ie]]); kz = [c[0] for c in ch] + [1.0]
    for k in range(3): F[j, k] = PP._pch(z, list(zip(kz, P3[:, k])))
    lg = np.linalg.norm(F - Xr, axis=1, keepdims=True); De = _n(F - Xr); Dg = np.where((s < se)[:, None], _n(De * .8 + D * .5), De); H = lambda t: (2 * t ** 3 - 3 * t ** 2 + 1) * Xr + (t ** 3 - 2 * t * t + t) * D * lg + (-2 * t ** 3 + 3 * t * t) * F + (t ** 3 - t * t) * Dg * lg
    R += [H(t) for t in (.012, .026, .042, .062, .38, .70, 1.0)]; nS = np.concatenate([K.normale(K.vers_carte(F)[0])]); R += [F - nS * z_ / IN for z_ in (1.2, 2.4, 3.6, 5.0, 6.5)]; P = np.stack(R)
    S0 = section(np.array([A_B]))[:, 0]; P = P + (S0 - P[:, 0])[:, None] * (1 - _s(s, 0, se * .45))[None, :, None]; return P, N, U


def accoudoir():
    """(maille, points de la bande, stations) : dessus arriere, bande (rouleau, joue) d'un bout a l'autre, ilot"""
    f0 = FENTE_A; spe = np.array([f0 - .062, f0 - .045, f0 + .045, f0 + .062, A_J, A_B]); A = np.unique(np.r_[np.linspace(-141.7, A_B, 58), spe]); k = np.isin(A, spe); A = A[k | (np.abs(A[:, None] - spe).min(1) > .11)]
    P1 = section(A); P2, N2, U2 = _tourne(); B = np.concatenate([P1, P2[:, 1:]], 1); jf = np.flatnonzero(np.abs(A - f0) < .05); B[:, jf, 0] += .30 * np.r_[np.zeros(3), .5, np.ones(len(B) - 4)][:, None]
    # dessus : du pied au rouleau, jusqu'a A_J
    g = A <= A_J + 1e-6; Ad = A[g]; fi = P1[0, g, 0]; xw = np.minimum(pied(Ad)[:, 0] + .22, _pch(Ad, PP.XF) + .3); D = np.stack([sur_dessus(xw + (fi - xw) * f, Ad) for f in (0, .17, .34, .51, .68, .85)] + [P1[0, g]]); nl = lambda a: _n(np.stack([-_pch(a, TX), np.ones(len(a)), np.zeros(len(a))], 1))
    m = PP.nappe(B, BAS, np.array([-.8, .6, 0.])); d = PP.nappe(D, BAS, np.array([0, 1.0, 0])); nA = len(A); nd = len(Ad); k = B.shape[1]; N0 = d.N.reshape(7, nd, 3)[-1] + m.N.reshape(len(B), k, 3)[0, :nd]; N0 = _n(N0); d.N[6 * nd:] = N0; m.N[:nd] = N0; ne = _n(np.stack([-_pch(A[nd:], TX), np.ones(nA - nd), -np.gradient(_pch(A, YT), A)[nd:]], 1)); m.N[nd:nA] = ne; m.N[nA:k] = N2[1:]
    jn = np.array([r * k + jf[0] for r in range(4, len(B) - 1)]); no = np.isin(m.F.min(1), jn); m = m._extrait(~no) + m._extrait(no).etiquette(NOIR)
    # ilot : bord = joint avec le dessus (points memes), rouleau, S
    X0 = np.concatenate([D[:, -1][::-1][:1] * 0 + P1[0, nd - 1:nA], P2[0, 1:], D[:-1, -1]]); C, n, u, v, r = PP.trou_buse(1)[1]; w = np.linspace(0, 2 * np.pi, 49)[:-1]; ci = C + r * (np.cos(w)[:, None] * u + np.sin(w)[:, None] * v); tr = trou_tirette(); loops = [uv_(X0), uv_(ci), uv_(tr)]
    aire = lambda q: (q[:, 0] * np.roll(q[:, 1], -1) - q[:, 1] * np.roll(q[:, 0], -1)).sum(); loops = [q if aire(q) > 0 else q[::-1] for q in loops]; Q, F = K.remplit(loops, (6.0, 6.0)); S_, NS = surface(Q); n0 = len(X0); V0 = X0 if aire(uv_(X0)) > 0 else X0[::-1]; S_[:n0] = V0; i = Maille(S_, NS, F, Q * IN, BAS)
    f = S_[F[:, :3]]; s = (np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]) * NS[F[:, 0]]).sum(1); i.F = np.where((s < 0)[:, None] & (F[:, 3:] < 0), F[:, [0, 2, 1, 3]], np.where((s < 0)[:, None], F[:, [0, 3, 2, 1]], F)); fb = PP.nappe(np.stack([ci, ci - n * .74]), NOIR, np.broadcast_to(C - ci, (2, len(ci), 3)), True)
    fb = fb + PP.nappe(np.stack([ci - n * .74, C - n * .74 + (ci - C) * .02]), NOIR, n, True); return K.detend(m + d + i + fb), B, np.r_[A, np.full(k - nA, A_B)]


def couture(P, A, r=2):
    """piqure sur l'epaule du rouleau, du bout arriere jusqu'a droite de la bouche d'air"""
    X = P[r]; N = _n(np.cross(np.gradient(X, axis=0), P[r + 1] - P[r - 1])); N = N * np.sign(N @ [-.7, .7, 0])[:, None]; k = int(np.argmin(X[:, 0] + 10 * (X[:, 2] < -119.5))); g = (X[:, 2] > FENTE_A + .08) & (np.arange(len(X)) < k + 4); return X[g], N[g]


'''+t[b:]
t=t.replace("A = np.linspace(-139.9, -123.9, 90)","A = np.linspace(-139.7, -124.0, 90)").replace("_s(A, -139.95, -138.9), _s(A, -123.85, -124.9)","_s(A, -139.75, -138.7), _s(-A, 123.95, 125.0)")
a=t.index("def repere_tirette():"); t=t[:a]+'''def trou_tirette():
    """trou de la platine dans l'ilot : son contour, 1,5 mm en dedans, pose sur la surface"""
    M = repere_tirette(); L, H, k = TIR["L"] - .12, TIR["H"] - .12, TIR["k"]; q = np.concatenate([np.linspace(a, b, n, endpoint=False) for a, b, n in (((-L / 2, -H / 2), (L / 2, -H / 2), 14), ((L / 2, -H / 2), (L / 2, H / 2), 5), ((L / 2, H / 2), (-L / 2, H / 2), 14), ((-L / 2, H / 2), (-L / 2, -H / 2), 5))]); X = np.c_[q[:, 0] - k * q[:, 1], q[:, 1], np.zeros(len(q)), np.ones(len(q))] @ M.T; return surface(uv_(X[:, :3]))[0]


'''+t[a:]
open(f,"w",encoding="utf-8",newline="\n").write(t)
