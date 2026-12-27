# @avant dec
# ================================================================== normales exactes
_NOR = []


# @avant dec
def note(P, N):
    """retient la normale exacte de la surface aux points P : elle remplacera celle des facettes (voir champ)."""
    P = np.asarray(P, float); N = np.broadcast_to(np.asarray(N, float), P.shape).reshape(-1, 3); k = np.isfinite(N).all(1) & (np.linalg.norm(N, axis=1) > 1e-9); _NOR.append((P.reshape(-1, 3)[k], N[k] / np.linalg.norm(N[k], axis=1)[:, None])); return P


# @avant dec
def nor_x2(P, X, e=2e-3):
    """normale de la surface x = ±X(y, a) aux points P : gradient de x² - X², régulier au bord d'attaque comme sur une arête arrondie ; les pas rentrent dans la matière."""
    P = np.asarray(P, float); x, y, a = P[..., 0], P[..., 1], P[..., 2]; f = lambda y, a: X(y, a) ** 2; f0 = f(y, a); g = np.stack([2 * x, (f(y - e, a) - f0) / e, (f(y, a - e) - f0) / e], -1); return g / np.maximum(np.linalg.norm(g, axis=-1), 1e-12)[..., None]


# @avant dec
def nor_y2(P, M=None, D=None, e=2e-3):
    """la même pour une voilure : gradient de (y - M)² - D², M milieu et D demi-épaisseur."""
    M, D = M or milieu_plan, D or demi_plan; P = np.asarray(P, float); x, y, a = P[..., 0], P[..., 1], P[..., 2]; f = lambda x, a: (y - M(x, a)) ** 2 - D(x, a) ** 2; f0 = f(x, a); g = np.stack([(f0 - f(x - e, a)) / e, 2 * (y - M(x, a)), (f0 - f(x, a - e)) / e], -1); return g / np.maximum(np.linalg.norm(g, axis=-1), 1e-12)[..., None]


# @avant dec
def nor_s(S, u, v, hu, hv, vers):
    """normale d'une surface donnée par ses paramètres, S(u, v), tournée du côté de vers (points -> directions)."""
    n = np.cross(S(u + hu, v) - S(u - hu, v), S(u, v + hv) - S(u, v - hv)); l = np.linalg.norm(n, axis=-1)[..., None]; n = np.where(l > 1e-12, n / np.maximum(l, 1e-12), np.nan); return np.where((n * vers).sum(-1)[..., None] < 0, -n, n)


# @avant dec
def champ(p, nom, reg, angle=35.0, ecart=16.0, tol=2e-3):
    """objet Blender aux normales exactes : en chaque coin, une face de peau prend celle de sa surface ; les autres gardent la moyenne pondérée. Les reflets passent ainsi d'une facette et d'une pièce à l'autre sans cassure."""
    import atlas as AT
    from mathutils.kdtree import KDTree
    o = objet(p, nom, angle=angle); AT.normales_ponderees(o)
    if not reg: return o
    me = o.data; P, R = (np.concatenate([r[i] for r in reg]) for i in (0, 1)); t = KDTree(len(P)); nv, nl, nf = len(me.vertices), len(me.loops), len(me.polygons); X, C, vi, N, tot = np.empty(3 * nv), np.empty(3 * nl), np.empty(nl, np.int32), np.empty(3 * nf), np.empty(nf, np.int32)
    for i, q in enumerate(P): t.insert(q, i)
    t.balance(); me.vertices.foreach_get("co", X); me.corner_normals.foreach_get("vector", C); me.loops.foreach_get("vertex_index", vi); me.polygons.foreach_get("normal", N); me.polygons.foreach_get("loop_total", tot); h = lambda q: np.stack([q[:, 0], q[:, 2], -q[:, 1]], 1); X, C, N = h(X.reshape(-1, 3)) / IN, h(C.reshape(-1, 3)), h(N.reshape(-1, 3)); f = np.repeat(np.arange(nf), tot); pres = [[r[1] for r in t.find_range(q, tol)] for q in X]; m = math.cos(math.radians(ecart)); n = 0
    for l in range(nl):
        k = pres[vi[l]]
        if k: d = R[k] @ N[f[l]]; j = int(np.argmax(d)); C[l], n = (R[k[j]], n + 1) if d[j] > m else (C[l], n)
    me.normals_split_custom_set(np.stack([C[:, 0], -C[:, 2], C[:, 1]], 1).tolist()); me.update(); o["normales"] = "champ"; o["coins_exacts"] = round(n / nl, 3); return o


# @avant dec
def serre(S, ang=5.5, pas=1.5, t0=0.0, t1=1.0, q=2.0, n=None, k=1600):
    """valeurs de t, de t0 à t1, telles que d'une à la suivante la ligne S(t) tourne d'au plus ang degrés et avance d'au plus pas pouces ; q > 1 affine l'échantillon près de t0 (bord d'attaque)."""
    t = t0 + (t1 - t0) * np.linspace(0, 1, k + 1) ** q; d = np.diff(np.asarray(S(t), float), axis=0); l = np.linalg.norm(d, axis=1); u = d / np.maximum(l, 1e-12)[:, None]; w = np.degrees(np.arccos(np.clip((u[1:] * u[:-1]).sum(1), -1, 1))); C = np.r_[0, np.cumsum(np.hypot(.5 * (np.r_[w[0], w] + np.r_[w, w[-1]]) / ang, l / pas))]; n = n or max(1, int(np.ceil(C[-1] - 1e-6))); return np.interp(np.linspace(0, C[-1], n + 1), C, t)


# @avant dec
def flancs(P, X=None, fin=None, **k):
    """nappe d'une surface x = X(y, a) et son miroir droit, normales exactes."""
    N = nor_x2(P, X or x_derive); note(P, N); note(np.asarray(P) * MIR, N * MIR); return paire(P, fin or EXT, **k)
# @ote FAV
# @avant derive
RECOUVRE = .45                                                                     # la tôle s'arrête sous le boudin, à cette distance de son bord arrière ; dessous, le nez est caché
def derive():
    """partie fixe : peau gauche et droite, du bord arrière du boudin à la lèvre, creux noir autour du nez de la direction, étagère sous la corne."""
    L = []; H = []; a0, a1 = float(BOUDIN_AR(70)), float(fente(70)); kf = serre(lambda t: np.stack([x_derive(70.0, a0 + (a1 - a0) * t), 0 * t, a0 + (a1 - a0) * t], 1), 3.4, 4.6, q=1.0); m = len(kf)
    for y0, y1 in rangs_derive():
        s = np.array([y0, float(depart(y0))]); r = np.array([y1, float(fente(y1))]); d = r - s; k0 = 0.0
        if y0 > 43.3:                                                               # rencontre du rang avec le bord arrière du boudin
            g = lambda k: (s[1] + k * d[1]) - BOUDIN_AR(s[0] + k * d[0]); k1 = .6
            for _ in range(50):
                c = (k0 + k1) / 2; (k0, k1) = (c, k1) if g(c) > 0 else (k0, c)
        k = np.r_[max(0, k0 - RECOUVRE / abs(d[1])), k0 + (1 - k0) * kf]; q = s + k[:, None] * d; L.append(np.c_[x_derive(q[:, 0], q[:, 1]), q]); H.append(y1)
    b = L[0].copy(); b[:, 2] += .6 - 1.5 * (b[:, 2] - b[0, 2]) / (b[-1, 2] - b[0, 2]); b[:, 1] = Y_TOIT3(b[:, 2]) - .55; b[:, 0] = x_derive(b[:, 1], b[:, 2]); L.insert(0, b); H.insert(0, b[-1, 1])      # rang noyé sous la peau
    a = np.r_[-362.15, -363.45, -364.55, -365.3, -366.31, -368.62, np.linspace(-369.0, -384.9, m - 5)]; y = np.where(a > -368.7, Y_JS(a), 95.08 - (-369.0 - a) * .030); L.append(np.c_[x_derive(y, a), y, a]); H.append(y[-1])
    P = np.array(L); q = flancs(P, ref=m, U0=-P[:, m, 2], V=P[:, :, 1])
    # lèvres et creux : anneau de treize points par rang, de la lèvre gauche à la lèvre droite
    A = []; fi = np.linspace(46, -46, 9)
    for p in P:                                                                     # sous 28 : le fond du creux, plat, juste au-dessus de la peau du toit
        x, y, a = p[-1]; h = max(y, 28.0); rn, _ = nez_dir(h); c = float(axe_dir(h)); A.append([(x, y, a), (x - .06, y, a + .01)] + [((rn + JEU_NEZ) * sn(f), h, c + OBL * (rn + JEU_NEZ) * cs(f)) for f in fi] + [(-(x - .06), y, a + .01), (-x, y, a)])      # la levre suit son rang : relevee avec le fond, elle vrillait la peau du pied
    A = np.array(A); q = q + nappe(A[:, :2], EXT) + nappe(A[:, 1:-1], NOIR, ref=5, V=A[:, 0, 1]) + nappe(A[:, -2:], EXT) + echelle(P[:, 0], P[:, 0] * MIR, NOIR)      # derrière l'arête dorsale et sous le boudin : une cloison
    q = q + echelle(P[0], P[0] * MIR, NOIR) + bouche(A[0], NOIR)                    # dessous, noyé
    t = P[-1]; return q + echelle(t[:-1], t[:-1] * MIR, EXT) + bouche(np.vstack([t[-2:-1], A[-1], t[-2:-1] * MIR]), EXT)
# @avant derive
HAUT_S = lie(0, .36, .70, 1, 1 + np.linspace(0, 1, 15)[1:])                         # rangs du saumon et de la corne : trois à plat, puis le dessus, en demi-cercle, de 6,4° en 6,4° (voir y_rond)
def saumon():
    """saumon de dérive, devant la corne : dessus arrondi, face arrière noire en retrait. Une couronne suit le contour (bord d'attaque puis sommet) à travers l'arrondi ; une grille remplit le flanc jusqu'au joint et à la face arrière."""
    y0, y1 = 95.64, float(Y_JS(-368.8)) + .04; a0, a1 = float(ba_derive(y0)), float(A_SAUMON(y1)); w = 1.45
    a = -368.3333 - 5.7167 * serre(lambda t: np.stack([Y_HAUT(-368.3333 - 5.7167 * t), -368.3333 - 5.7167 * t], 1), 6.4, 1.5, q=1.0); y = np.linspace(y0, 102.45, 4); C = np.vstack([np.stack([y, ba_derive(y)], 1), np.stack([Y_HAUT(a), a], 1)[1:]]); n = len(C); e = 1e-3
    T = np.where(np.arange(n)[:, None] < 4, [[1, -1.0626]], np.stack([Y_HAUT(C[:, 1] - e) - Y_HAUT(C[:, 1] + e), np.full(n, -2 * e)], 1)); T /= np.linalg.norm(T, axis=1)[:, None]; T[3] = unit(T[2] + T[4]); D = np.stack([T[:, 1], -T[:, 0]], 1); D[0] = 0, -1; D[-1] = unit(np.array([y1, a1]) - C[-1])      # tangente, direction rentrante
    def x_(i, v): q = C[i] + np.asarray(v)[..., None] * D[i]; return x_haut(q[..., 0], q[..., 1])
    v = np.array([serre(lambda t: np.stack([x_(i, w * t), w * t], 1), 6.4, 9.0, q=2.6, n=13) for i in range(n)]) * w; X = np.stack([np.r_[0, x_(i, v[i, 1:])] for i in range(n)]); q = C[:, None] + v[..., None] * D[:, None]; B = np.stack([X, q[..., 0], q[..., 1]], -1)
    # flanc : grille entre la couronne, le joint du bas et la face arrière
    ab = np.array([a0 - w, -363.9, -365.3, -366.31, -367.5, a1]); m = n - len(ab); I = B[:, -1, 1:]; bas = np.stack([Y_JS(ab) + .04, ab], 1); bas[0] = I[0]; r = np.linspace(0, 1, m + 1)[:, None]; g, h, c = I[:m + 1], I[m:], bas; dr = c[-1] + (h[-1] - c[-1]) * r
    l = lambda p: np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; l1, l2, l3 = (l(p) / l(p)[-1] for p in (c, h, g)); s = np.linspace(0, 1, m + 1)[:, None]; t = ((1 - s) * l1 + s * l2)[..., None]; s = (l3[:, None] * (1 - t[..., 0]) + r * t[..., 0])[..., None]
    F = (1 - s) * c[None] + s * h[None] + (1 - t) * g[:, None] + t * dr[:, None] - ((1 - s) * (1 - t) * c[0] + (1 - s) * t * c[-1] + s * (1 - t) * h[0] + s * t * h[-1]); F = np.stack([x_haut(F[..., 0], F[..., 1]), F[..., 0], F[..., 1]], -1); F[:, 0], F[-1] = B[:m + 1, -1], B[m:, -1]
    for q in (B, F): N = nor_x2(q, x_haut); note(q, N); note(q * MIR, N * MIR)
    L = np.linalg.norm(np.diff(B, axis=1), axis=2); L = np.c_[np.cumsum(L[:, ::-1], 1)[:, ::-1], np.zeros(n)]; UB = B[:, -1:, 1:] - L[..., None] * D[:, None]; UB, UF = (np.stack([-u[..., 1], u[..., 0]], -1) for u in (UB, F[..., 1:])); q = Piece()
    for c in (np.ones(3), MIR): q = q + nappe(B * c, EXT, UV=UB); _DEC[0] -= 1; q = q + nappe(F * c, EXT, UV=UF)      # une seule plage de peinture par flanc
    e, b = np.vstack([F[:, -1], B[-1, ::-1][1:]]), np.vstack([B[0], F[0, 1:]]); g = np.vstack([e, [[-e[-2, 0], e[-2, 1], e[-2, 2]]]]); g = np.vstack([g[:1] - (g[1:2] - g[:1]), g]); g = (g[2:] - g[:-2])[:, :2]; g /= np.linalg.norm(g, axis=1)[:, None]; i = e.copy(); i[:, 0] -= .07 * g[:, 1]; i[:, 1] += .07 * g[:, 0]; i[-1, 0] = 0; i[0, 1] = y1 + .07; i[:, 2] = A_SAUMON(i[:, 1]); f = i.copy(); f[:, 2] += .22
    q = q + paire(np.stack([e, i]), EXT) + paire(np.stack([i, f]), NOIR) + echelle(f, f * MIR, NOIR)
    q = q + nappe(np.stack([np.stack([e[0], i[0]]), np.stack([e[0], i[0]]) * MIR]), EXT) + nappe(np.stack([np.stack([i[0], f[0]]), np.stack([i[0], f[0]]) * MIR]), NOIR)
    return q + echelle(b, b * MIR, NOIR)
def arete_dorsale():
    """arête dorsale, du toit au bord d'attaque de la dérive : flancs tendus, bord supérieur arrondi."""
    ap = lie(-242.4, -242.9, -243.8, -245.6, -248, -251, -254.5, -258.5, -263, -268, -273, -278, -282.5, -286.5, -290.2, -293.6, -296.6, -299.2, -301.4, -303.3, -305.0, -306.5, -308.1, float(ba_derive(47.2))); k = lie(np.arange(17), np.arange(17, 22), 22, 22.35, 22.65, 22.85, 23); ap = S.pchip(np.arange(24.0), ap)(k); n = len(ap); yp = _BA_DOR(ap); pe = -(_BA_DOR(ap + .3) - _BA_DOR(ap - .3)) / .6      # montée vers l'arrière
    j = 17; aq = np.where(np.arange(n) <= j, ap - pe * (yp - Y_TOIT3(ap)) * .95, 0.0); aq[:j + 1] = ap[0] + (aq[:j + 1] - ap[0]) * (-302.1 - ap[0]) / (aq[j] - ap[0]); xq = np.where(np.arange(n) <= j, _PIED_DOR(aq), 0.0); yq = np.zeros(n); yq[:j + 1] = S.toit(xq[:j + 1], aq[:j + 1])[:, 1]; yq[j] = 30.5
    yq[j:] = S.pchip(np.arange(7.0), np.array([30.5, 33.8, 37.2, 40.4, 43.3, 45.6, 47.2]))(k[j:] - 17); aq[j + 1:] = depart(yq[j + 1:]); xq[j:] = x_derive(yq[j:], aq[j:]); xq[-1] = 0
    Q0, Q1 = np.stack([yp, ap], 1), np.stack([yq, aq], 1); d = Q1 - Q0; l = np.linalg.norm(d, axis=1); tg = np.stack([pe, -np.ones(n)], 1); tg /= np.linalg.norm(tg, axis=1)[:, None]; si = np.abs(d[:, 0] * tg[:, 1] - d[:, 1] * tg[:, 0]) / np.maximum(l, 1e-9); A = np.minimum(2 * _R_DOR(ap) * si * l, 1.72 * xq ** 2); larg = lambda t: np.sqrt(np.maximum(A[:, None] * t + (xq ** 2 - A)[:, None] * t ** 2, 0))
    i = 13; t = serre(lambda t: np.stack([larg(t[None])[i], si[i] * l[i] * t], 1), 6.5, 2.4, q=2.2); X = larg(t[None]); X[:, 0] = 0; X[0] = 0; X[-1] = 0; P = np.concatenate([X[..., None], Q0[:, None] + d[:, None] * t[None, :, None]], -1)
    G = lambda p, a: np.gradient(p, k, axis=0) if a == 0 else np.stack([.5 * A[:, None] + (xq ** 2 - A)[:, None] * t, np.maximum(X, 1e-9) * d[:, :1], np.maximum(X, 1e-9) * d[:, 1:]], -1); N = np.cross(G(P, 0), G(P, 1)); N = np.where(N[..., :1] + N[..., 1:2] < 0, -N, N); N[0] = N[-1] = np.nan; N[:, 0] = np.stack([np.zeros(n), np.ones(n), pe], 1) / np.hypot(1, pe)[:, None]; N[0] = np.nan; note(P, N); note(P * MIR, N * MIR)
    r = len(t) - 1; b = P[:, -1].copy(); m = np.arange(n) < j; b[m, 1] -= .5; b[m, 0] += np.where(xq[m] > .3, .06, 0); b[j] = (3.03, 29.85, -301.45); b[j + 1:] = P[j + 1:, -1]; P = np.concatenate([P, b[:, None]], 1)      # jupe noyée sous la peau
    q = paire(P, EXT, ref=r, U0=-P[:, r, 2], V=P[:, :, 1]); r = P[j:, -1]; return q + echelle(r, r * MIR, NOIR) + echelle(P[:j + 1, -1], P[:j + 1, -1] * MIR, NOIR)
