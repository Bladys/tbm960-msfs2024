# ================================================================== attaches des rails et chape centrale
def _plans(k):
    o = np.array(G.RAILS[k].pt(0, 0, 0)); return o, *[np.array(G.RAILS[k].pt(*e)) - o for e in np.eye(3)]


def h_peau(k, s, t, face="b"):
    """hauteur h (mm) de la peau exterieure au point (s, t) du repere du rail"""
    o, es, eh, et = _plans(k); s, t = np.broadcast_arrays(np.asarray(s, float), np.asarray(t, float)); h = np.full(s.shape, 300.0); f = G.y_haut if face == "h" else G.y_bas
    for _ in range(14): P = o + s[..., None] * es + h[..., None] * eh + t[..., None] * et; h = h + (np.asarray(f(P[..., 0].ravel(), P[..., 2].ravel())).reshape(s.shape) - P[..., 1]) / G.H_VOLET[1] * 25.4
    return h


S_LONG = dict(I=-333.1, C=-285.4, E=-232.8)                                          # face arriere du longeron dans le repere de chaque rail
def chapes():
    """ferrures en U boulonnees sur le longeron, axe, ecrou : deux par rail lateral"""
    p = Piece(); L = [("I", (-309, 552), FO.enveloppe([(-309, 552, 10.5), (-331, 557, 2), (-331, 541, 2)], 16)), ("I", (-296, 399), FO.enveloppe([(-296, 399, 11.5), (-331, 414, 2), (-331, 384, 2)], 16)),
                     ("E", (-209, 336), FO.enveloppe([(-209, 336, 10.5), (-231, 349, 2), (-231, 324, 2)], 16)), ("E", (-208, 216), [(-232.8, 247), (-224.0, 243.4), (-218.2, 214.5), (-214, 207.6), (-206, 206.0), (-199.6, 211), (-198.6, 219), (-212, 262), (-232.8, 276)])]
    for k, (s, h), C in L:
        x0 = S_LONG[k]; M = MR[k]
        for a in (-1, 1): p = p + blo([(max(q[0], x0 + .3), q[1]) for q in C], min(a * 7.8, a * 11.6), max(a * 7.8, a * 11.6), .5, "aile_int_blanc", bas=.5).T(M)
        y = [q[1] for q in C if q[0] < x0 + 6]; y0, y1 = min(y), max(y); p = p + blo(coins([(-22, y0, 4), (22, y0, 4), (22, y1, 4), (-22, y1, 4)], 46), x0 + .3, x0 + 4.6, .6, "aile_int_blanc").T(M @ FO.repere((0, 0, 0), (1, 0, 0), (0, 0, 1)) @ np.diag([1, -1, 1, 1.0]))
        for t in (-17, 17): p = p + hexa(8.0, 3.6, 1.8, "cadmium_jaune").T(M @ FO.repere(((x0 + 4.5) * K, (y0 + y1) / 2 * K, t * K), (1, 0, 0)))
        p = p + hexa(12.0, 5.0, 0, "cadmium_jaune").T(loc(k, s, h, 11.5)) + crenele(11.0, 5.4, 4.0, "acier_usine", False).T(loc(k, s, h, -11.5, (0, 0, -1)))
    return p


def chape_c():
    """chape du galet central : semelle boulonnee sous le volet, deux joues triangulaires dissymetriques, axe a ecrou crenele"""
    s0, s1 = G.RAIL_CENTRAL["chape"]["s"]; g = V.GAL["C"][0]; l = 44.0; h = h_peau("C", np.array([s0, s1, (s0 + s1) / 2, (s0 + s1) / 2]), np.array([0, 0, -l, l])); a, b = (h[1] - h[0]) / (s1 - s0), (h[3] - h[2]) / (2 * l); n = norme_((-a, 1, -b)); m = (s0 + s1) / 2; M = loc("C", m, h.mean() - .4, 0, n, (0, 0, 1))      # Z hors du volet vers le haut, X vers le bout d'aile, Y vers l'avant ou l'arriere
    if (np.linalg.inv(MR["C"]) @ M)[0, 1] < 0: M = M @ np.diag([-1, -1, 1, 1.0])
    w = (s1 - s0) / 2; C = coins([(-l, -w, 15), (-17, -w + 6, 14), (17, -w + 6, 14), (l, -w, 15), (l, w, 15), (17, w - 6, 14), (-17, w - 6, 14), (-l, w, 15)], 30); H4 = [(x, y) for x in (-31, 31) for y in (-w + 13, w - 13)]; p = plaque(C, -5.0, 0, [(rond(x, y, 3.2, 10), "bronze") for x, y in H4], ch=.8).T(M)
    for x, y in H4: p = p + rev([(0, 3.1), (0, 7.4), (.9, 7.4), (.9, 3.1)], 14, "bronze", ferme=True).T(M @ FO.repere((x * K, y * K, -4.7 * K), (0, 0, -1))) + hexa(7.5, 3.4, 1.6, "cadmium_jaune").T(M @ FO.repere((x * K, y * K, -5.4 * K), (0, 0, -1)))
    hs = h_peau("C", np.array([-46.0, 30.0]), 0.0) - 4.2; J = FO.enveloppe([(-44, hs[0] - 1.2, 1.2), (30, hs[1] - 1.2, 1.2), (g[0], g[1], 12.0)], 24)
    for a in (-1, 1): p = p + blo(J, min(a * 10.5, a * 15.5), max(a * 10.5, a * 15.5), .8, bas=.8).T(MR["C"]) + ext([(-40, hs[0] + .5), (-40, hs[0] - 7), (26, hs[1] - 7), (26, hs[1] + .5)], min(a * 15.3, a * 16.4), max(a * 15.3, a * 16.4)).T(MR["C"])
    return p + rev([(-19, 0), (-19, 5.6), (-18.4, 6.2), (-15.6, 6.2), (-15.6, 5.0), (15.6, 5.0), (15.6, 0)], 16, "acier_usine").T(loc("C", *g)) + crenele(13.0, 6.0, 4.2, "acier_usine").T(loc("C", *g, 15.4, (0, 0, 1), (.6, .8, 0)))


def norme_(v): v = np.array(v, float); return tuple(v / np.linalg.norm(v))


def attaches_c():
    """boulon du bossage, pied avant, pastille de levage octogonale, cornieres du carenage, lanieres de masse"""
    p = Piece(); s, h = -118, 279
    for z in (1, -1): p = p + rev([(-.5, 0), (-.5, 12), (1.6, 12), (1.6, 0)], 18, "acier_nu").T(loc("C", s, h, z * 5.9, (0, 0, z))) + hexa(13.0, 5.4 if z > 0 else 6.5, 0 if z > 0 else 2.5, "cadmium_jaune").T(loc("C", s, h, z * 7.4, (0, 0, z)))
    for s0, s1 in ((-137, -106), (-247, -205)):
        hh = h_peau("C", np.array([s0, s1]), 0.0); p = p + blo(coins([(s0, -19, 5), (s1, -19, 5), (s1, 19, 5), (s0, 19, 5)], 46), 0, max(1.5, float(hh.min()) - 294.2 - .5), .4, "train_blanc").T(MR["C"] @ FO.repere((0, 294.0 * K, 0), (0, 1, 0), (1, 0, 0)))
        for t in (-13, 13): p = p + hexa(8.0, 3.8, 1.6, "cadmium_jaune").T(loc("C", (s0 + s1) / 2, 294.2, t, (0, -1, 0)))
    P = G.RAIL_CENTRAL["pastille"]; hp = lambda s: float(h_peau("C", s, 0.0)); sp = -300.0
    for _ in range(6): sp += (float(G.RAIL_C.pt(sp, hp(sp), 0)[2]) - P["a"]) * 25.4
    a = (hp(sp + 20) - hp(sp - 20)) / 40; bt = float(h_peau("C", sp, 20.0) - h_peau("C", sp, -20.0)) / 40; M = loc("C", sp, hp(sp) - .4, 0, norme_((a, -1, bt)), (1, a, 0)); R = P["d"] / 2 - 4
    p = p + blo([polaire(R / math.cos(math.pi / 8), 22.5 + 45 * i) for i in range(8)], 0, 4.0, .8, "primaire_vert").T(M) + rev([(3.6, 0), (3.6, 15), (5.4, 14), (8.0, 12), (8.0, 0)], 20, "primaire_vert").T(M)
    for i in range(6): p = p + fente(4.4, .7, "cadmium_jaune", 30 * i, 1.2, 5).T(M @ FO.repere((29 * math.cos((60 * i + 30) * RAD) * K, 29 * math.sin((60 * i + 30) * RAD) * K, 4.0 * K), (0, 0, 1)))
    for t in (-30, 30):      # cornieres
        hh = h_peau("C", np.array([-262.0, -108.0]), t) - .5; C = [(-262, hh[0]), (-262, hh[0] - 12), (-236, hh[0] - 24), (-120, hh[1] - 34), (-108, hh[1] - 24), (-108, hh[1])]; p = p + plaque(coins([(*q, 4) for q in C], 46), t - .8, t + .8, [(rond(q, float(h_peau("C", q, t)) - 12, 4.6, 12), None) for q in (-226, -121)], fin="composite_blanc", ch=.3).T(MR["C"])
    return p


def lanieres():
    """petite laniere metallique a vis cruciforme et rondelle de caoutchouc, sur une bande de primaire, sous la peau fixe pres des rails I et C"""
    p = Piece()
    for k, t, s0, s1 in (("I", -48.0, -214.0, -150.0), ("C", -64.0, -190.0, -128.0)):
        h = h_peau(k, np.array([s0, s1]), t); a = (h[1] - h[0]) / (s1 - s0); M = loc(k, (s0 + s1) / 2, h.mean() - .3, t, norme_((a, -1, 0)), (1, a, 0)); l = (s1 - s0) / 2
        p = p + blo(coins([(-l, -7.5, 2), (l, -7.5, 2), (l, 7.5, 2), (-l, 7.5, 2)], 46), 0, .7, .2, "primaire_jaune").T(M) + blo(coins([(-l + 14, -5.6, 1), (l - 2, -6.6, 6), (l - 2, 6.6, 6), (-l + 14, 5.6, 1)], 46), .9, 2.1, .3, "train_blanc").T(M) + rev([(1.8, 0), (1.8, 7.0), (2.6, 7.4), (4.0, 6.6), (4.0, 0)], 16, "caoutchouc_noir").T(M @ tra((l - 10) * K, 0, 0)) + croix(4.0, 5.0, 2.0, "visserie", 25, 12, 1.1).T(M @ tra((l - 10) * K, 0, 0)) + fente(3.6, 1.8, "visserie", 60).T(M @ tra((-l + 6) * K, 0, .7 * K))
    return p


def palier_e():
    """bague du roulement interieur de l'aileron dans le rail externe, et sa plaquette a trois vis six pans, face vers l'aileron"""
    s, h = G.RAIL_EXTERNE["palier_aileron"]; m = lambda t, z=1: loc("E", s, h, t, (0, 0, z))
    p = rev([(-7.4, 5.6), (-7.4, 7.2), (-6.4, 9.0), (-6.6, 11.8), (-7.2, 12.2), (-7.2, 14.1), (7.6, 14.1), (7.6, 5.6)], 24, "acier_usine", ferme=True).T(m(0)); C = FO.enveloppe([(15.5 * math.cos(q * RAD), 15.5 * math.sin(q * RAD), 7.0) for q in (90, 210, 330)], 20); p = p + plaque(C, 7.1, 9.6, [(rond(0, 0, 9.6, 18), None)], fin="acier_nu", ch=.5).T(m(0))
    for q in (90, 210, 330): p = p + hexa(7.0, 3.0, 0, "primaire_jaune", 4.6).T(loc("E", s + 15.5 * math.cos(q * RAD), h + 15.5 * math.sin(q * RAD), 9.5))
    return p


# ================================================================== carenages : coques de 2,5 mm ; quille et flancs des cotes communes, section relevee sur les vraies pieces
QUILLES = dict(                                                                      # quille mobile abaissee de 5 mm au plus sous le bout des rails C et E (tolerance des cotes : 12 mm)
    I=G.CARENAGES["I"]["mobile"], C=[(0, 211), (70, 209.5), (140, 208.8), (220, 216), (317, 232), (363, 316)], E=[(0, 151), (70, 148.2), (132, 146.6), (200, 150), (262, 157), (308, 236)])
SECTION = dict(                                                                      # demi-largeurs (-1 : cote fuselage, 1 : cote bout d'aile) et profondeur, de la base a la quille
    C=[(-1, 0), (-.945, .06), (-.86, .2), (-.775, .42), (-.70, .62), (-.56, .81), (-.32, .95), (0, 1.0), (.32, .95), (.56, .81), (.70, .62), (.775, .42), (.86, .2), (.945, .06), (1, 0)],
    I=[(-1, 0), (-.93, .06), (-.80, .2), (-.67, .42), (-.54, .64), (-.36, .83), (-.10, .96), (.18, 1.0), (.50, .965), (.74, .86), (.88, .68), (.935, .45), (.955, .2), (.97, .06), (1, 0)],
    E=[(-1, 0), (-.94, .07), (-.86, .22), (-.76, .42), (-.62, .60), (-.38, .77), (-.02, .90), (.34, .985), (.58, 1.0), (.80, .955), (.93, .84), (.985, .66), (1.0, .42), (1.0, .2), (1.0, 0)])
JOINT = dict(fixe=-10.0, mobile=0.0)                                                 # joint droit de 10 mm entre les deux moities


def _lin(P, s):
    """ligne douce par les points (s, h) : interpolation cubique monotone par morceaux"""
    P = np.array(P, float); x, y = P[:, 0], P[:, 1]; d = np.diff(y) / np.diff(x); m = np.r_[d[0], np.where(d[1:] * d[:-1] > 0, 2 * d[1:] * d[:-1] / np.where(d[1:] + d[:-1] == 0, 1, d[1:] + d[:-1]), 0), d[-1]]; s = np.asarray(s, float); i = np.clip(np.searchsorted(x, s) - 1, 0, len(x) - 2); l = x[i + 1] - x[i]; u = (s - x[i]) / l
    return (1 + 2 * u) * (1 - u) ** 2 * y[i] + u * (1 - u) ** 2 * l * m[i] + u * u * (3 - 2 * u) * y[i + 1] + u * u * (u - 1) * l * m[i + 1]


def coque(k, moitie):
    """points (stations, section, 3) de la face exterieure, en mm dans le repere du rail"""
    D = G.CARENAGES[k]; t0, t1 = D["t"]; S = np.array(SECTION[k]); a, b = S.T; tm, w = (t0 + t1) / 2, (t1 - t0) / 2
    if moitie == "fixe":
        Q = D["fixe"]; s0, s1 = Q[0][0], JOINT["fixe"]; u = np.array([0, .035, .09, .16, .25, .36, .48, .61, .74, .87, 1.0]); s = np.repeat((s0 + (s1 - s0) * u)[:, None], len(a), 1); f = 1 - (1 - u) ** 1.95; c = np.interp(u, [0, 1], [.35 if k != "E" else .0, 0]); tk = tm + w * a[int(np.argmax(b))]; m = (tm * (1 - c) + tk * c) if k != "E" else tm + (t1 - tm) * .55 * (1 - f)
        t = m[:, None] + (w * f)[:, None] * a[None]
        if k == "E": t = np.minimum(t, t1)
        q = _lin([(s0, 0.0)] + [(x, float(h_peau(k, x, tm)) - y) for x, y in Q[1:]] + [(s1 + 1, float(h_peau(k, s1, tm)) - Q[-1][1])], s[:, 0])[:, None]
    else:
        Q = QUILLES[k]; (se, he), (sh_, hh) = Q[-2], Q[-1]; u = np.array([0, .10, .22, .35, .48, .61, .74, .87, 1.0]); fin_ = se + (1 - b) * (sh_ - se); s = JOINT["mobile"] + (fin_[None] - JOINT["mobile"]) * u[:, None]; f = 1 - .16 * np.clip((s - 60) / (sh_ - 60), 0, 1) ** 1.3; t = tm + w * f * a[None]
        if k == "E": t = np.where(a[None] >= .98, t1, np.minimum(t + (1 - f) * w, t1))
        q = None
    hb = h_peau(k, s, t)
    if moitie == "mobile":
        te = {"I": 372.0, "C": 312.0, "E": 262.0}[k]; g = np.clip((s - te + 60) / (Q[-1][0] - te + 60), 0, 1); g = g * g * (3 - 2 * g); hb = hb * (1 - g) + (hh + (s - sh_) * .0) * g; kq = _lin(Q[:-1] + [(sh_, he + (he - Q[-3][1]) / (se - Q[-3][0]) * (sh_ - se))], s); h = hb - .4 - b[None] * (hb - kq)
    else: h = hb - .4 - b[None] * q * np.ones_like(s)
    return np.stack([s, h, t], -1)


def carenage(k, moitie, ep=2.5):
    """coque fermee : face exterieure peinte, face interieure stratifiee, tranches ; petite levre evasee a la base"""
    P = coque(k, moitie); n, m = P.shape[:2]; du = np.gradient(P, axis=0); dv = np.gradient(P, axis=1); N = np.cross(du, dv); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); N = N * (1 if N[n // 2, m // 2, 1] < 0 else -1)      # vers l'exterieur (vers le bas a la quille)
    if moitie == "fixe": N[0] = N[1]
    J = P - N * ep; J[:, 0, 1] = P[:, 0, 1]; J[:, -1, 1] = P[:, -1, 1]
    if moitie == "fixe": J[0] = P[0] + np.array([0, -.9, 0]) + (J[1] - P[1]) * 0; J[0, :, 0] += 3.0; J[1:, :, 0] = np.maximum(J[1:, :, 0], P[0, 0, 0] + 4.0)
    for j, sgn in ((0, -1), (m - 1, 1)):      # levre
        if k == "E" and j: continue
        P[:, j, 2] += sgn * 3.0
    V_ = [tuple(q * K) for q in np.concatenate([P.reshape(-1, 3), J.reshape(-1, 3)])]; F, U, X = [], [], []; I = lambda i, j, c: c * n * m + i * m + j; lv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[-1 if moitie == "fixe" else 0], axis=0), axis=1))] * K; EXT, INT = "fuselage_ext", "composite_int"
    for i in range(n - 1):
        for j in range(m - 1):
            for c in (0, 1): q = [I(i, j, c), I(i, j + 1, c), I(i + 1, j + 1, c), I(i + 1, j, c)]; uv = [(P[a, b, 0] * K + 60 * c, lv[b]) for a, b in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))]; F.append(q if c == 0 else q[::-1]); U.append(uv if c == 0 else uv[::-1]); X.append(EXT if c == 0 else INT)
    def bord(L, fin, dec):
        a = 0.0
        for p, q in zip(L[:-1], L[1:]): l = float(np.linalg.norm(P[p] - P[q])) * K; F.append([I(*p, 0), I(*p, 1), I(*q, 1), I(*q, 0)]); U.append([(dec + a, 0), (dec + a, .1), (dec + a + l, .1), (dec + a + l, 0)]); X.append(fin); a += l
    bord([(i, 0) for i in range(n)], EXT, 200); bord([(i, m - 1) for i in range(n)][::-1], EXT, 230); bord([(n - 1, j) for j in range(m)], EXT, 260); bord([(0, j) for j in range(m)][::-1], EXT, 290); q = Piece()
    for fin in (EXT, INT):
        z = [i for i, x in enumerate(X) if x == fin]; q = q + Piece().ajoute(V_ if fin == EXT else V_, [F[i] for i in z], [U[i] for i in z], fin)
    p = q.T(MR[k]); nn = lambda i, j: N[i, j]
    if moitie == "fixe":      # bourrelet noir colle sur la tranche du joint
        L = J[-1] * .35 + P[-1] * .65; L[:, 0] += 2.6; p = p + FO.balaye([tuple(v * K) for v in L], 2.7 * K, 6, "joint_noir", True).T(MR[k])
    VIS = dict(fixe=dict(I=(-171.1, -174.9), C=(-167.0, -171.2), E=(-161.4, -166.6)), mobile=dict(I=(-183.0, -189.2), C=(-176.9, -180.6, -187.3), E=(-174.9, -177.6)))[moitie][k]
    for a in VIS:
        for cote in (0, 1):
            sv = 0.0
            for _ in range(8): sv += (float(G.RAILS[k].pt(sv, 300 if k != "E" else 230, 0)[2]) - a) * 25.4
            X_, Y_ = _surface(P, N, sv, 10.5, cote); plat = k == "E" and cote; p = p + croix(4.4, .25, 2.2, "vis_peinte" if not plat else "vis_noire", 30 * a % 90, 12, 1.2).T(MR[k] @ FO.repere(tuple(X_ * K), tuple(Y_)))
    if moitie == "fixe": X_, Y_ = _surface(P, N, -51.0, None, 0); p = p + rev([(-.6, 0), (-.6, 2.5), (.06, 2.5), (.06, 0)], 10, "fond_vis").T(MR[k] @ FO.repere(tuple(X_ * K), tuple(Y_)))      # drain
    return p


def _surface(P, N, s, prof, cote):
    """point et normale de la coque a l'abscisse s, a la profondeur prof (mm) sous la base du cote donne (None : quille)"""
    j = P.shape[1] // 2; i = int(np.clip(np.searchsorted(P[:, j, 0], s) - 1, 0, len(P) - 2)); u = float(np.clip((s - P[i, j, 0]) / (P[i + 1, j, 0] - P[i, j, 0]), 0, 1)); L, M = P[i] * (1 - u) + P[i + 1] * u, N[i] * (1 - u) + N[i + 1] * u
    if prof is None: j = int(np.argmin(L[:, 1])); return L[j], M[j] / np.linalg.norm(M[j])
    o = range(len(L)) if cote == 0 else range(len(L) - 1, -1, -1); o = list(o); h0 = L[o[0], 1]
    for a, b in zip(o[:-1], o[1:]):
        if h0 - L[b, 1] >= prof: w = (prof - (h0 - L[a, 1])) / (L[a, 1] - L[b, 1]); v = M[a] * (1 - w) + M[b] * w; return L[a] * (1 - w) + L[b] * w, v / np.linalg.norm(v)
    return L[o[2]], M[o[2]]
