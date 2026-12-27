def vhf(nom, M):
    """lame, pied évasé, six poches, plaque et bande de bord d'attaque, normales exactes. Chaque flanc est une nappe repérée par f (0 au bord d'attaque, pi au bord de fuite) et v (le long du profil du pied, puis la hauteur) ; le bas suit l'arête haute de la plaque."""
    K = Coque(); xa, xb, _ = lame_com(); n = 10; ph = np.linspace(0, PI, n + 1); z1, v0 = COM["z1"], PIED_COM["v"][0]; A2 = lambda f, v: np.broadcast_arrays(np.asarray(f, float), np.asarray(v, float))

    def place(f, v):                                                            # x et z se tiennent : la plaque plonge avec x, les bords de la lame reculent avec z
        zn, h, k = pied_com(v); z = zn; s = (1 - np.cos(f)) / 2
        for _ in range(25): x = xa(z) + (xb(z) - xa(z)) * s; z = zn + (nez_com(x) - z1) * k
        return x, z, h

    def P(f, v, c): f, v = A2(f, v); x, z, h = place(f, v); return np.stack([x, c * np.where(np.sin(f) < -1e-9, -1, 1) * flanc_com(x, z, h), z], -1)

    def N(f, v, c): f, v = A2(np.minimum(f, .955 * PI), v); e, g = 1e-3, np.where(v < v0 + .003, 0, 3e-3); q = -c * np.cross(P(f + e, v, c) - P(f - e, v, c), P(f, v + 3e-3, c) - P(f, v - g, c)); return q / np.linalg.norm(q, axis=-1, keepdims=True)
    ff = np.linspace(0, PI, 400); L0 = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P(ff, .8, 1), axis=0), axis=1))]; ech = lambda v: (xb(v) - xa(v)) / (xb(.8) - xa(.8)); f_x = lambda x, z: np.arccos(np.clip(1 - 2 * (x - xa(z)) / (xb(z) - xa(z)), -1, 1))

    def plan(f, v): f, v = A2(f, v); return np.stack([xa(v) + np.interp(f, ff, L0) * ech(v), v], -1)
    etire = lambda D: np.stack([D[:, 0], np.where(D[:, 1] < .4465, .4465 + (D[:, 1] - .4465) * 2.5, D[:, 1])], 1)      # le conge du pied est etire pour la triangulation
    Z = np.array([1.15, 1.45, 1.9, 2.65, 9.82]); VA, VF = np.array([.80, .57, .42, v0]), np.array([.72, .4465, v0]); BA, BF, NA, NF = K.pts(P(0, Z, 1)), K.pts(P(PI, Z, 1)), K.pts(P(0, VA, 1)), K.pts(P(PI, VF, 1)); haut = {}; pieds = {}
    for c in (1, -1):
        G = [[BA[r]] + K.pts(P(ph[1:-1], z, c)) + [BF[r]] for r, z in enumerate(Z)]; NG = [N(ph, z, c) for z in Z]; UG = [plan(ph, z) * (-c, 1) for z in Z]; haut[c] = G[-1]
        for r in range(len(Z) - 1):
            for j in range(n): q = [(r, j), (r, j + 1), (r + 1, j + 1), (r + 1, j)][::-c]; K.face([G[a][b] for a, b in q], [NG[a][b] for a, b in q], [UG[a][b] for a, b in q])
        # ---- bas de la nappe, du nez vers l'arriere, avec les trois poches : bord de la nappe et bord du sol de la plaque
        xj = place(ph[1:-1], np.full(n - 1, v0))[0]; bas, sol, fb, vb = [NA[-1]], [NA[-1]], [0.0], [v0]; po = []; vz = np.linspace(v0, .4465, 60); zz = pied_com(vz)[0]
        for xc, B in POCHES: B = np.array(B)[[0, 2, 5, 7, 9, 11]]; B = np.r_[B, (B * (-1, 1))[::-1][1:]] + (xc, 0); po.append(np.c_[B[:, 0], np.where(B[:, 1] < .4465, np.interp(B[:, 1], zz, vz), B[:, 1])])
        L = [(x, None) for x in xj if all(x < e[:, 0].min() - .12 or x > e[:, 0].max() + .12 for e in po)] + [(float(b[:, 0].mean()), k) for k, b in enumerate(po)]; L.sort(key=lambda q: q[0])
        for x, k in L:
            if k is None: f = float(f_x(x, nez_com(x))); i = K.pts(P([f], [v0], c)); bas += i; sol += i; fb.append(f); vb.append(v0); continue
            B = po[k]; m = len(B) - 1; fe = f_x(B[:, 0], pied_com(B[:, 1])[0]); X = P(fe, B[:, 1], c); io = K.pts(X); t = np.gradient(X[:, :2], axis=0); g = np.c_[-t[:, 1], t[:, 0], 0 * t[:, 0]] * c; g /= np.linalg.norm(g, axis=1, keepdims=True); b = [io[0]] + K.pts(np.c_[X[:, :2], np.full(m + 1, z1)][1:-1]) + [io[-1]]
            bas += io; fb += list(fe); vb += list(B[:, 1]); sol += b; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X[:, :2], axis=0), axis=1))]; u0 = np.array([12 + 2 * k, 3 * c])
            for i in range(m): q = [(io, i, X[i, 2]), (io, i + 1, X[i + 1, 2]), (b, i + 1, z1), (b, i, z1)][::c]; w = [a[j] for a, j, _ in q]; q = [r for j, r in enumerate(q) if w[j] not in w[:j]]; K.face([a[j] for a, j, _ in q], [g[j] for _, j, _ in q], [u0 + (-c * s[j], y) for _, j, y in q])
        pieds[c] = sol + [NF[-1]]; I_ = list(G[0]) + NF + bas[::-1] + NA[:-1][::-1]; f_ = np.r_[ph, [PI] * len(VF), fb[::-1], [0.0] * (len(VA) - 1)]; v_ = np.r_[np.full(n + 1, Z[0]), VF, vb[::-1], VA[:-1][::-1]]; bord = plan(f_, v_); Q = []
        for i, v in enumerate((.36, .4465, .62, .87)): a, b = float(xa(v)), float(plan(PI, v)[0]); Q += [(a + .11, v), (b - .09, v)] + [(x, v) for x in np.arange(a + .38 + .17 * (i % 2), b - .28, .36)]
        Q = np.array(Q, float); be = etire(bord); Q = Q[T.dedans(etire(Q), be)]; Q = Q[T.distance(etire(Q), be) > .09]; fq = np.interp((Q[:, 0] - xa(Q[:, 1])) / ech(Q[:, 1]), L0, ff); I_ += K.pts(P(fq, Q[:, 1], c)); D = np.r_[bord, Q]; K.dessus(etire(D) * (-c, 1), I_, N(np.r_[f_, fq], np.r_[v_, Q[:, 1]], c), [list(range(len(bord)))], D * (-c, 1))
    q = haut[1][::-1] + haut[-1][1:-1]; K.face(q, [K.UP] * (2 * n), [(20 + K.v[i][0], 12 + K.v[i][1]) for i in q])
    # ---- plaque : dessus, arete cassee, flanc ; l'arriere suit le bord de fuite
    C0 = contour_com(n=5); x = C0[:, 0]; w = np.clip((x - 2.9) / 2.013, 0, 1); w = w * w * (3 - 2 * w); recul = lambda z: np.c_[(z - .129) * .484 * w, 0 * x]; Ce = C0 + recul(z1); g = dehors(Ce); Ci = Ce - .025 * g; g3 = np.c_[g, 0 * x]

    def nd(x): p = (nez_com(x + .005) - nez_com(x - .005)) / .01; q = np.stack([-p, 0 * p, 1 + 0 * p], 1); return q / np.linalg.norm(q, axis=1, keepdims=True)
    dedans = pieds[1][::-1] + pieds[-1][1:-1]; ie = K.pts(np.c_[Ci, nez_com(Ci[:, 0])]); I_ = dedans + ie; D = np.array([K.v[i][:2] for i in I_]); a, b = len(dedans), len(I_); K.dessus(D + (20, 8), I_, nd(D[:, 0]), [list(range(a)), list(range(a, b))]); r1 = K.pts(np.c_[Ce, nez_com(x) - .025]); r2 = K.pts(np.c_[C0 + recul(-.06), np.full(len(C0), -.06)]); K.bande(ie, r1, nd(Ci[:, 0]), g3, (20, 5.6)); K.bande(r1, r2, g3, g3, (20, 5.2))
    vhf_bande(K); return K.objet(nom, M)


def vhf_tube(M):
    """tube horizontal : bout avant coupé droit, arête cassée (N961PG), cylindre de 14,22 mm [O], cône long, bouchon arrondi au bout."""
    r, b = .280, .130; x0 = COM["x_tube"]; K = Coque(); K.tourne([(0, 0), (r - .028, 0)], 14, (0, -4)); K.tourne([(r - .028, 0), (r, .028)], 14, (0, 0)); K.tourne([(r, .028), (r, 8.892 - x0), (b, 16.16 - x0)] + [(b * math.cos(t), 16.19 - x0 + b * math.sin(t)) for t in np.radians([35, 65])] + [(0, 16.19 - x0 + b)], 14, (0, 1), lisse=True)
    q = Coque(); q.avec(K, repere((x0, 0, COM["zt"]), (1, 0, 0), (0, 0, 1))); return q


def vhf_bande(K, e=.020):
    """bande de protection du bord d'attaque, en léger relief sur la lame et son pied : contour du dessin, .83 po de large, bas échancré, coin arrondi en haut ; ses bords plongent dans la lame."""
    xa = lame_com()[0]; R = []; zr, xr = [.412, .425, .457, .503, .563, .635, .718, .775, .821, .937], [.42, .492, .617, .738, .850, .950, 1.035, 1.094, 1.143, 1.295]; Z = (.412, .425, .470, .563, .718, .937, 1.4, 2.2, 5.0, 9.40, 9.56, 9.63, 9.652)
    for i, z in enumerate(Z):
        a = float(xa(z)); l = (np.interp(z, zr, xr) - a) if z < .937 else .829 - (.0 if z < 9.5 else .06 - math.sqrt(max(0, .0036 - max(0, z - 9.592) ** 2))); t = np.r_[1 - np.cos(np.linspace(0, PI / 2, 13)) * 1.0, 1.0]; x = a + np.r_[(l - .035) * t[:-1], l]; h = demi_com(x, z); h[0] = 0; u = -.004 if i in (0, len(Z) - 1) else e; H = np.stack([np.r_[a - 1.5 * u, x[1:]], h + np.r_[0, np.full(12, u), -.004], np.full(14, z)], 1); R.append(np.r_[H[::-1], (H * (1, -1, 1))[1:]])
    K.nappe(R, (48, 0), (False, False), [0, 1, 2, 3, 4, 5, 6, 7, 9, 10, 12], [0, 1, 5, 9, 13, 17, 21, 25, 26], ferme=False)


def contour_elt(r=.14, n=12):
    """semelle : grand arrondi devant, plus étroite derrière, bout arrière arrondi de rayon r."""
    e = ELT; l = e["x1"] - e["x0"]; x = l * corde(4000); y = e["w"] * forme_elt(x / l); a, b = l - .5, l
    for _ in range(40): c = (a + b) / 2; a, b = (c, b) if np.hypot(x - c, y).min() > r else (a, c)
    t, L = x[np.hypot(x - a, y).argmin()], a + r; f = lambda s: np.where(s * L > t, np.sqrt(np.maximum(r * r - (s * L - a) ** 2, 0)), np.interp(s * L, x, y)); return anneau((e["x0"], 0, 0), (e["x0"] + L, 0, 0), 1, f, s=tour(f, L, n, .3))[:, :2]


def elt(nom):
    """semelle épaisse à bord rond, cône à proue pointue et dos creux, manchon à lèvre ronde, tige effilée à embout. Rend l'objet et son repère (Z normale à la peau, X vers l'arrière, origine sur l'axe de la tige)."""
    A, B = ELT_AXE; t = (B - A) / np.linalg.norm(B - A); q = np.linspace(-1.5, 1.5, 61); P = A + q[:, None] * t; k = float(np.interp(0, P[:, 1] - S.toit(P[:, 0], P[:, 2])[:, 1], q)); O = A + k * t; X, N = sur_peau([O[0]], [O[2]]); M = repere(X[0], N[0], (0, 0, -1)); D = np.linalg.inv(M)[:3, :3] @ t; M = M @ rot("Z", math.degrees(math.atan2(D[1], D[0]))); iM = np.linalg.inv(M); D = iM[:3, :3] @ t; D = np.array([D[0] / D[2], 0, 1.0])      # tourne de 6 degres vers l'axe de l'avion : la tige mesuree reste dans le plan de symetrie de l'antenne
    K = Coque(); C = contour_elt(); g = dehors(C); n = len(C); h = ELT["h"]; pl = lambda c, z: np.c_[c, np.full(len(c), z)]; R = [pl(C - e * g, z) for e, z in ((.055, h), (.014, h - .020), (0, h - .056), (0, -.06))]; E, _ = K.empile(R, g, (0, 4), np.c_[g, np.zeros(n)]); K.face(E[0], [K.UP] * n, [(x, 9 + y) for x, y, _ in R[0]])
    u = D / np.linalg.norm(D); G = D * ELT["zg"]; e1 = np.array([u[2], 0, -u[0]]); e1 /= np.linalg.norm(e1); e2 = np.cross(u, e1); r = ELT["r"]; bt = lambda s, r: (*(G + s * u - r * e1)[[2, 0]], *(G + s * u + r * e1)[[2, 0]], r)      # anneau rond du manchon a la distance s de son bout
    Q = lisse1(np.arange(9), np.array(CONE_ELT + [bt(-.05, r)]), np.r_[0, 1, np.linspace(2, 8, 13)]); Q = np.r_[Q, [bt(-.018, r - .010), bt(-.002, r - .036), bt(.004, r - .075)]]; k = np.clip(1 - np.linspace(-.12, 1.0, len(Q)), 0, 1)      # k : proue pointue au pied, section ronde en haut
    K.nappe([anneau((q[1], 0, q[0]), (q[3], 0, q[2]), q[4], lambda s, k=k_: ovale(s) ** np.where(s < .5, 1 + .32 * k, 1 + .12 * k), s=corde(24)) for q, k_ in zip(Q, k)], (24, 6), (False, True), [0, 1, 3, 5, 8, 11, 14, 16, 17], 3)
    l = float(np.linalg.norm((iM @ np.r_[B, 1])[:3] - G)); w = np.arange(30) * PI / 15; K.nappe([G + s * u + r_ * (np.cos(w)[:, None] * e1 + np.sin(w)[:, None] * e2) for s, r_ in ((-.05, .2235), (.03, .2235), (l * .45, .1885), (l - .555, .154), (l - .545, .172), (l - .515, .200), (l - .46, .213), (l - .20, .217), (l - .10, .195), (l - .035, .135), (l - .004, .055))], (30, 6), (False, True), [0, 2, 3, 5, 7, 8, 9, 10], 3); return K.objet(nom, M), M


def contour_marker(e=0.0, pas=30):
    """semelle à pans coupés arrondis, un peu plus effilée devant."""
    l, w, ((qa, fa), (qr, fr)) = MARK["l"], MARK["w"] - e, MARK["bout"]; k = .5 * e; return np.array(adouci([(e, -qa + k), (fa + k, -w), (l - fr - k, -w), (l - e, -qr + k), (l - e, qr - k), (l - fr - k, w), (fa + k, w), (e, qa - k)], [.16, .22, .20, .14, .14, .20, .22, .16], pas))


def nervure(n=6, na=3, nb=3):
    """anneaux et normales de la nervure, du dessus au pied des congés : flancs en dépouille, bouts ronds en plan."""
    h, hs, l = MARK["h"], MARK["hs"], MARK["l"]; t = np.linspace(-PI / 2, PI / 2, n); co, si = np.cos(t), np.sin(t); R, N = [], []

    def coupe(s0, k, ro, r):                                                    # (demi-largeur, hauteur, inclinaison de la normale)
        d = math.atan(k); c, s = math.cos(d), math.sin(d); p = s0 * c + .32 * s; zc, zp = h - ro, hs + r; a, b = np.linspace(PI / 2, d, na), np.linspace(d, PI / 2, nb); return np.r_[np.stack([(p - ro - zc * s) / c + ro * np.cos(a), zc + ro * np.sin(a), a], 1), np.stack([(p + r - zp * s) / c - r * np.cos(b), zp - r * np.sin(b), b], 1)]
    for (y, z, f), (xa, za, fa), (xr, zr, fr) in zip(coupe(*MARK["flanc"]), coupe(*MARK["av"]), coupe(*MARK["ar"])):
        g_ = max(.36, y); r, m = [], []                                         # g_ : longueur de l'arrondi du bout en plan
        for x, zt, ft, e in ((-xr, zr, fr, 1), (-xa, za, fa, -1)):
            X = x + g_ - g_ * co; fi = f + (ft - f) * co * co; g = np.stack([co / g_, si / y], 1) * e; g /= np.linalg.norm(g, axis=1, keepdims=True); r.append(np.stack([l - X if e > 0 else X, e * y * si, z + (zt - z) * co * co], 1)); m.append(np.c_[g * np.cos(fi)[:, None], np.sin(fi)])
        R.append(np.concatenate(r)); N.append(np.concatenate(m))
    return R, N


def marker(nom):
    """repère : X vers l'arrière, Z normale à la peau. Semelle mince à pans coupés, nervure debout en flèche."""
    P, N = sur_flanc(MARK_Y, MARK_A, -1); X = P[1] - P[0]; N = N.mean(0); M = repere(P[0], N - (N @ X) * X / (X @ X), X); K = Coque(); hs = MARK["hs"]; an, nn = nervure(); A, _ = K.empile(an, nn[0][:, :2] + 1e-9, (0, 4), nor=nn); K.face(A[0], [K.UP] * len(A[0]), [(x, 6 + y) for x, y, _ in an[0]])
    Ci, Ce = contour_marker(.016), contour_marker(); gc = dehors(Ce); nc = len(Ce); pl = lambda C, z: np.c_[C, np.full(len(C), z)]; IE = K.pts(pl(Ci, hs)); D = np.concatenate([an[-1][:, :2], Ci]); na = len(an[-1]); K.dessus(D, A[-1] + IE, np.tile(K.UP, (len(D), 1)), [list(range(na)), list(range(na, len(D)))])
    B = K.pts(pl(Ce, hs - .03)); Bb = K.pts(pl(Ce, -.08)); G = np.c_[gc, np.zeros(nc)]; K.bande(IE, B, np.tile(K.UP, (nc, 1)), G, (0, 9)); K.bande(B, Bb, G, G, (0, 8.7)); return K.objet(nom, M), M


def contour_com3(n1=4, n2=6):
    return anneau((0, 0, 0), (4.47, 0, 0), .86, lambda s: goutte(s, .55, 1.8, .8, 2.0), s=corde_goutte(.55, n1, n2))[:, :2]


def com3(nom):
    """sections entre les deux bords relevés sur F-HAHF (deux photos) et N330KT, d'accord à .1 po, tournées jusqu'au manchon horizontal, puis tige de 4,5 mm. Rend le repère de la semelle et l'objet."""
    n0 = lambda a: float(sur_peau([0.0], [a], True)[0][0, 1]); f = lambda a, y: np.array([0.0, y, a]); y0 = n0(-103.3)
    # (bord d'attaque a, y), (bord de fuite a, y), demi-epaisseur, melange semelle -> lame
    L = [((-101.12, y0 - .06), (-105.20, y0 - .06), .42, 1), ((-101.14, y0 - .10), (-105.16, y0 - .10), .385, 1), ((-101.24, y0 - .16), (-105.02, y0 - .16), .335, .8), ((-101.42, y0 - .25), (-104.80, y0 - .25), .295, .5), ((-101.66, -26.62), (-104.71, -26.66), .27, .25), ((-102.12, -27.12), (-104.77, -27.12), .21, 0), ((-102.50, -27.62), (-104.90, -27.62), .185, 0), ((-103.29, -28.95), (-105.27, -28.95), .170, 0), ((-103.95, -30.1), (-105.59, -30.1), .160, 0), ((-104.90, -31.8), (-106.08, -31.75), .150, 0), ((-105.56, -32.93), (-106.40, -32.66), .148, 0), ((-105.82, -33.27), (-106.53, -32.98), .147, 0), ((-106.07, -33.49), (-106.65, -33.15), .146, 0), ((-106.34, -33.60), (-106.77, -33.25), .146, 0), ((-106.62, -33.64), (-106.90, -33.33), .146, 0), ((-107.0, -33.655), (-107.08, -33.355), .146, 0), ((-108.55, -33.70), (-108.55, -33.40), .146, 0), ((-108.62, -33.665), (-108.62, -33.44), .110, 0)]
    q = np.array([(*p, *q, w, m, min(1, max(0, (i - 8) / 3))) for i, (p, q, w, m) in enumerate(L)]); j = np.r_[0:4, np.linspace(3, 15, 25)[1:], 16, 17]; q = lisse1(np.arange(len(q)), q, j)
    R = [anneau(f(k[0], k[1]), f(k[2], k[3]), k[4], (lambda s, m=k[5], o=k[6]: m * goutte(s, .52, 1.8, .8, 2.0) + (1 - m) * ((1 - o) * profil(s, .32, .45, .06) + o * ovale(s))), (1, 0, 0), s=serre3(corde_goutte(.42, 4, 5))) for k in q]
    K = Coque(); K.nappe(R, (0, 0), (False, True), [0, 1, 2, 3, 5, 7, 10, 17, 19, 21, 23, 25, 27, 28, 29], 3); M = assise(0, -100.98, -105.45, True); K.avec(pastille(contour_com3(), .115, .03, pas=1), M, 20); w = -np.arange(8) * PI / 4; c = np.stack([np.cos(w), np.sin(w), 0 * w], 1)
    K.nappe([np.array([0, y, a]) + r * c for y, a, r in ((-33.55, -108.5, .09), (-33.60, -110.5, .09), (-33.70, -114.0, .089), (-33.80, -117.40, .088), (-33.80, -117.45, .06))], (30, 0), (False, True), [0, 1, 3, 4]); return M, K.objet(nom)


def radioalt(a, nom):
    """repère au centre, X vers l'arrière ; plaque à bord rond, vis à fleur."""
    M = assise(0, a + 1.825, a - 1.825, True) @ tra(1.825, 0, 0); return M, pastille(np.array(rect(3.65, 3.50, .24, pas=30)), .15, .11, pas=2).objet(nom, M)


def ailette():
    """semelle collée sur la peau (lobe arrière) et lame de 2 mm perpendiculaire, blanches comme les antennes du ventre quelle que soit la livrée (N330KT, F-HAHF, OE-EMH, N960DH) [M]. Rend la semelle (objet), la lame (Piece), et le contour de la semelle avec sa carte."""
    q = AIL; k = PL.Carte(130.0); H = k.flanc([(q["a0"], q["y0"]), (q["a1"], q["y1"])], 1); e = H[1] - H[0]; l = float(np.linalg.norm(e)); e = e / l; n = np.array([e[1], -e[0]]); n = n if n[0] < 0 else -n      # n : vers le ventre
    C = adouci([(0, 0), (l + .26, 0), (l + .26, .66), (l, .92), (l, q["w"]), (0, q["w"])], [.31, .33, .30, .16, .31, .31], 30); C = np.array([H[0] + x * e + y * n for x, y in C])
    s = T.tole("EQ_AILETTE_SEMELLE", k, C, d0=-.03, d1=.07, maille=(1.1, 3.0), biseau=.022, fin=BL, dos=False, bord=(.9, 2.6)); PL.recale(s)
    P = np.array([H[0] + q["v"][0] * n, H[0] + (l - .10) * e + q["v"][1] * n]); X, N = k.point(P), k.normale(P).mean(0); L = X[1] - X[0]; lg = float(np.linalg.norm(L)); M = repere(X[0], np.cross(N - (N @ L) * L / lg ** 2, L), L); sg = float((M @ np.array([0, 1, 0, 0]))[:3] @ N); D = [(0, .0), (lg, .0), (lg - .04, 2.80), (.72, 2.20), (.42, 2.00)]
    D = adouci(D, [0, 0, .10, .22, .22], 30); p = bloc([(x, y * sg) for x, y in D], -.04, .04, .018, BL, bas=.018); g = []                      # petit conge de pliage de chaque cote de la lame
    for c in (1, -1): F_ = [(.015 * c, .055), (.015 * c, .20), (.036 * c, .20), (.055 * c, .125), (.13 * c, .074), (.13 * c, .055)]; g.append(extrusion([(y * 1.0, z) for z, y in F_], .03, lg - .03, fin=BL).T(M @ repere((0, 0, 0), (1, 0, 0), (0, sg, 0))))
    return s, p.T(M) + somme(g), k, C
