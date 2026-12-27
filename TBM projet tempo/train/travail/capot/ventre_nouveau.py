# ------------------------------------------------------------------ ventre : ouverture du train avant, joints, ouies, sorties du separateur, goulotte
# Repere du ventre : (|x|, s, d), d = hauteur au-dessus de la face exterieure de la peau, vers l'interieur ; sur_ventre() passe au repere commun.
# Releve sur la photo de face 3l95vt (N964AR, 2024) et ses agrandissements, camera recalee ; recoupe avec les vues de cote de D-FBNV, N4MD, N961PG et la photo en vol.
OUIES = ((-49.9, -52.3, 11.9), (-54.5, -57.0, 12.1), (-59.1, -61.7, 12.3)); XI_OUIE = 7.7                    # (bord avant, levre arriere, bord exterieur) ; pas de 4,65 in
SORTIE_X, SORTIE_A, SORTIE_R = 11.4, -68.35, 2.42                                                            # trou rond affleurant, un de chaque cote
_jt = _pchip([-6, -3, 0, 3, 6, 10, 12, 14, 16, 18, 20, 22, 24, 26, 27, 28], [34.97, 35.26, 35.35, 35.26, 34.97, 34.32, 33.93, 33.5, 33.05, 32.6, 32.15, 31.75, 31.42, 31.22, 31.18, 31.21])      # joint avant : station selon la longueur d'arc comptee depuis l'axe du ventre (voir ligne_joint)
T_COIN = 16.5                                                                                               # la ou la peau passe a 45 deg : coupe en plan sous le ventre, coupe de profil sur le flanc
_jl = _pchip([36.5, 39.0, 45.0, 52.6, 60.0, 68.4, 77.3], [12.1, 12.3, 12.75, 13.2, 13.7, 14.1, 14.25])
joint_long = lambda a: float(_jl(-a))                                                                       # joints longitudinaux (|x|)
QUARTS = (-45.45, -53.3, -61.7, -70.2)                                                                       # vis quart de tour le long des joints longitudinaux
VIS_SORTIE = ((9.3, -66.2), (9.2, -70.7), (13.4, -65.5), (13.6, -70.6))
VIS_GOULOTTE = ((11.62, -44.3), (11.92, -45.3), (12.02, -46.4), (8.58, -46.9), (8.74, -48.2), (9.02, -49.28))


@lru_cache(None)
def _bas_ventre(s):
    """Dessous de la peau a la station s : |x| croissant, hauteur, longueur curviligne depuis le sommet."""
    d, L = _coupe(min(s, S_FIN)); i = len(d) - 1
    while i and d[i - 1, 0] > d[i, 0] + 1e-9:
        i -= 1
    return d[i:, 0][::-1], d[i:, 1][::-1], L[i:][::-1]


def y_bas(x, s):
    X, Y, _ = _bas_ventre(round(float(s), 3)); return float(np.interp(abs(x), X, Y))


def l_bas(x, s):
    X, _, L = _bas_ventre(round(float(s), 3)); return float(np.interp(abs(x), X, L))


@lru_cache(None)
def ligne_joint():
    """Joint avant du capot inferieur : colonnes t (arc depuis l'axe du ventre), s, |x|, y. Arc doux, du ventre (photo de face 3l95vt) au bas du flanc (proche de K.JOINT_AV_VENTRE), ou il rejoint a y = -12 le joint vertical sj(y)."""
    s1 = sj(-12.0); te = float(_coupe(s1)[1][-1] - abscisse(s1, y=-12.0)); G = []
    for t in np.r_[np.arange(0, T_COIN - .4, .75), T_COIN, np.arange(T_COIN + .75, te - .4, .75), te]:
        s = s1 if t == te else float(_jt(t)); d, L = _coupe(s); G.append((t, s, *(float(np.interp(L[-1] - t, L, d[:, i])) for i in (0, 1))))
    return np.array(G)


def joint_av(x):
    """Station du joint avant sous le ventre, a l'abscisse |x|."""
    G = ligne_joint(); G = G[G[:, 0] <= T_COIN]; return float(np.interp(abs(x), G[:, 2], G[:, 1]))


def joint_fl(y):
    """Station du joint avant sur le flanc, a la hauteur y."""
    G = ligne_joint(); G = G[G[:, 0] >= T_COIN]; return float(np.interp(y, G[:, 3], G[:, 1])) if y < -12.0 else sj(y)


def flanc_joint(j):
    """Profil (s + j, y) du joint sur le flanc, de y = -12 jusque sous le ventre."""
    G = ligne_joint(); G = G[G[:, 0] >= T_COIN][::-1]; return [(s + j, y) for _, s, _, y in G] + [(G[-1, 1] + j, -60.0)]


def sur_ventre(p, c=1):
    """Pose sur le ventre une piece dessinee en (|x|, s, d)."""
    q = Piece(); q.v = np.array([(c * x, y_bas(x, s) + d, A_S - s) for x, s, d in p.v]).reshape(-1, 3); q.f = p.f if c > 0 else [f[::-1] for f in p.f]; q.uv = p.uv if c > 0 else [u[::-1] for u in p.uv]; q.m = p.m; return q


def tole(A, B, fin, fin_dedans=None, fin_chant=None, ferme=False, dec=0.0):
    """Tole fermee entre deux grilles de points de meme taille : A dehors, B dedans ; ferme : chaque file se referme sur elle-meme."""
    A, B = np.asarray(A, float), np.asarray(B, float); m, n = A.shape[:2]; o = m * n; V = np.vstack([A.reshape(-1, 3), B.reshape(-1, 3)]); F, U, M = [], [], []; nj = n if ferme else n - 1
    R = np.concatenate([A, A[:, :1]], 1); u = np.zeros((m, n + 1)); u[:, 1:] = np.cumsum(np.linalg.norm(np.diff(R, axis=1), axis=2), 1); v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=2).mean(1))]
    for i in range(m - 1):
        for j in range(nj):
            k = (j + 1) % n; q = (i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j); w = [(u[i, j] + dec, v[i]), (u[i, j + 1] + dec, v[i]), (u[i + 1, j + 1] + dec, v[i + 1]), (u[i + 1, j] + dec, v[i + 1])]
            F.append(q); U.append(w); M.append(fin); F.append(tuple(a + o for a in q[::-1])); U.append([(x + 200, y) for x, y in w[::-1]]); M.append(fin_dedans or fin)
    if ferme:
        bords = [[(i, j) for j in range(n)] + [(i, 0)] for i in (0, m - 1)]
    else:
        bords = [[(0, j) for j in range(n)] + [(i, n - 1) for i in range(1, m)] + [(m - 1, j) for j in range(n - 2, -1, -1)] + [(i, 0) for i in range(m - 2, -1, -1)]]
    for t, bord in enumerate(bords):
        arc, d_ = 0.0, dec + 500.0 + 200 * t
        for (ia, ja), (ib, jb) in zip(bord[:-1], bord[1:]):
            a, b = ia * n + ja, ib * n + jb; l = float(np.linalg.norm(V[a] - V[b])); h = float(np.linalg.norm(V[a] - V[a + o]))
            if arc > 9:
                arc = 0.0; d_ += 30
            F.append((a, a + o, b + o, b)); U.append([(d_ + arc, 0), (d_ + arc, h), (d_ + arc + l, h), (d_ + arc + l, 0)]); M.append(fin_chant or fin); arc += l
    return Piece().ajoute(V, F, U, M)


def _echancrures():
    """Stations (s, retrait) des flancs de l'ouverture : 0,2 in de jeu devant les noeuds des charnieres des trappes, qui affleurent la peau ; la premiere part du coin avant."""
    A = lambda f: A_S - KT.A_AVANT + f * (KT.A_AVANT - KT.A_ARRIERE); (a, b), (c, d) = ([A(f) for f in h] for h in KT.CHARNIERES[:2]); return [(a - 1, .21), (b + .10, .21), (b + .26, 0), (c - .26, 0), (c - .10, .20), ((c + d) / 2, .20), (d + .10, .20), (d + .26, 0)]


def contour_puits(e=0.0, sf=75.2):
    """Contour (x, s) de l'ouverture du train avant, elargi de e : bord avant droit, coins avant arrondis, flancs a KT.paroi_puits, echancres devant les charnieres."""
    s0, r = A_S - KT.A_AVANT - .06, .20; N = _echancrures(); w = lambda s: float(KT.paroi_puits(A_S - s)) + float(np.interp(s, *zip(*N))); x0 = w(s0 + r) - r; av = np.linspace(-x0, x0, 11)
    fl = [s for s, _ in N[1:]]; fl = sorted(fl + [s for s in np.arange(s0 + r + 1.2, sf - .6, 1.5) if min(abs(s - t) for t in fl) > .35] + [sf])
    arc = lambda a0, a1, c: [(c * x0 + r * math.cos(t), s0 + r + r * math.sin(t)) for t in np.radians(np.linspace(a0, a1, 6))]
    P = arc(180, 270, -1) + [(x, s0) for x in av[1:-1]] + arc(270, 360, 1) + [(w(s), s) for s in fl] + [(x, sf) for x in np.linspace(w(sf), -w(sf), 11)[1:-1]] + [(-w(s), s) for s in fl[::-1]]
    return rentre(P, -e) if e else P


def _pile(contours, fin):
    """Volume ferme qui passe par des contours (x, s) superposes ; chaque niveau : (contour, d) si d est une hauteur sur la peau, (contour, None, y) pour un plan."""
    G = [np.array([(x, y_bas(x, s) + q[1] if q[1] is not None else q[2], A_S - s) for x, s in q[0]]) for q in contours]; p = loft(G, fin, bouts=(True, True), lg=60)
    C = np.array(contours[-1][0]); n = len(C); d = np.roll(C, -1, 0) - C; l = np.hypot(*d.T); av = np.roll(d, 1, 0); tourne = np.abs(np.arctan2(av[:, 0] * d[:, 1] - av[:, 1] * d[:, 0], (av * d).sum(1))); arc = k = 0.0      # chants : longueur le long du bord et hauteur vraie, une bande par flanc ; les faces fondues apres la coupe gardent un depliage juste
    for j in range(n):
        if tourne[j] > math.radians(15):
            arc = 0.0; k += 1
        for i in range(len(G) - 1):
            p.uv[i * n + j] = [(5000 + 60 * k + arc + e, float(G[q][t % n][1])) for e, q, t in ((0, i, j), (l[j], i, j + 1), (l[j], i + 1, j + 1), (0, i + 1, j))]
        arc += float(l[j])
    return p


def outil_puits():
    """Ouverture : l'arete exterieure est cassee de 0,03 ; le chant garde la peinture du ventre."""
    C, E = contour_puits(), contour_puits(.07); return _pile([(E, None, -30.0), (E, -.05), (C, .04), (C, None, -17.5)], EXT)


def socle_ouverture():
    """Surepaisseur de peau autour de l'ouverture : le bord replie fait 0,28 in de haut, peau comprise, sur 0,10 de large."""
    C = contour_puits(.10, 75.0); return _pile([(C, -.4), (C, .28)], INT)


Q_PLAN = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, A_S], [0, 0, 0, 1.0]])                              # contour (x, s) -> repere commun, extrusion suivant y


def _perce(contour, c=1, fin=EXT):
    return extrusion([(c * x, s) for x, s in contour], -30, -20.5, fin=fin).T(Q_PLAN)


# Goulotte droite : tube rond, peint comme le ventre, qui sort par un trou ovale plus large que lui et pend vers l'arriere, coupe en biais.
# Cylindre ajuste aux contours de la photo de face (silhouettes et levre a 1,3 pixel pres) ; pente de 22 deg, saillie de 1,1 in et bord arriere confirmes par la vue de cote de N4MD, ou il est peint en dore comme le capot.
GOUL = dict(x=-10.37, a=-47.25, pente=22.0, lacet=-6.5, R=1.22, bout=.25, coupe=-19.5)
CONTOUR_GOUL = courbe([(x, A_S - a) for x, a in ((9.28, -43.85), (9.84, -44.12), (10.42, -44.2), (10.90, -44.36), (11.20, -44.78), (11.36, -45.5), (11.52, -46.4), (11.66, -47.4), (11.5, -48.6), (10.95, -49.14), (10.1, -49.28), (9.48, -49.1), (9.24, -48.6), (9.12, -47.6), (8.95, -46.8), (8.76, -45.9), (8.73, -44.9), (8.80, -44.2), (8.96, -43.93))], 3)      # (|x|, s)


def devant_joint(j):
    """Partie du ventre situee devant le joint avant (station joint_av + j)."""
    G = ligne_joint(); G = G[G[:, 0] <= T_COIN]; x1, y1 = G[-1, 2:]; y1 += .03 * (j > 0)                          # les deux panneaux ne se touchent pas dans l'epaisseur, au changement de coupe
    return extrusion([(-x1, 26.0), (x1, 26.0)] + [(x, s + j) for _, s, x, _ in G[::-1]] + [(-x, s + j) for _, s, x, _ in G[1:]], -30, y1, fin=EXT).T(Q_PLAN)


def outils_ventre():
    """Volumes retires de la peau du ventre."""
    T = [outil_puits(), _perce(CONTOUR_GOUL, -1)]
    for c in (1, -1):
        for af, al, xo in OUIES:
            T.append(_perce(rect(xo - XI_OUIE, af - al + .30, .10, (xo + XI_OUIE) / 2, A_S - (af + al - .30) / 2), c))
        T.append(_perce(cercle(SORTIE_X, A_S - SORTIE_A, SORTIE_R, 48), c))
        s0 = next(s for s in np.arange(33.0, 37.0, .01) if s >= joint_av(joint_long(A_S - s))); S = np.r_[s0, np.arange(36.0, 69.0, 1.5), 69.3]
        T.append(nappe([[(s, l_bas(joint_long(A_S - s) + k, s)) for k in (-.028, .028)] for s in S], c, -.3, .10, "interieur_noir"))                          # joint longitudinal, dans l'epaisseur de la peau
    return T


def ouie(af, al, xo):
    """Une ouie en tole : bord avant affleurant, volet incline qui descend vers l'arriere, joues triangulaires fermees, semelle collee sous la peau ; ouverte vers l'arriere. Repere du ventre."""
    sf, sl, t, e, xi = A_S - af, A_S - al, .055, .02, XI_OUIE; h0, h1 = EP + .015, EP + .065; chute = lambda x: .70 - .18 * (x - xi) / (xo - xi)
    X, Y = np.linspace(xi + e, xo - e, 7), np.linspace(xi + e + t, xo - e - t, 7); X_, Y_ = np.linspace(xi + e + .05, xo - e - .05, 7), np.linspace(xi + e + t + .05, xo - e - t - .05, 7)

    def file(sc, sp, sq, XX, YY, dp, dq):
        """sc : station de la semelle et du haut des joues ; sp, sq : stations du volet dehors et dedans ; dp, dq : ses hauteurs."""
        return [(xi - .35, sc, h0), (xi + e, sc, h0)] + [(x, sp, dp(x)) for x in XX] + [(xo - e, sc, h0), (xo + .35, sc, h0)], [(xi - .35, sc, h1), (xi + e + t, sc, h1)] + [(x, sq, dq(x)) for x in YY] + [(xo - e - t, sc, h1), (xo + .35, sc, h1)]
    R = [file(sf - .38, sf - .38, sf - .38, X_, Y_, lambda x: h0, lambda x: h1), file(sf + e, sf + e, sf + e + t, X_, Y_, lambda x: h0, lambda x: h1),
         file(sf + e + .001, sf + e, sf + e + t, X, Y, lambda x: .012, lambda x: .012 + t), file(sl + .30, sl, sl, X, Y, lambda x: -chute(x), lambda x: t - chute(x))]
    return tole([r[0] for r in R], [r[1] for r in R], "noir_satin")


def ouies_ventre():
    """Trois ouies de ventilation par cote et la bague des deux sorties rondes du separateur, qui depasse a peine de la peau."""
    p = Piece(); s, R = A_S - SORTIE_A, SORTIE_R; P = []
    for af, al, xo in OUIES:
        P.append(ouie(af, al, xo))
    P.append(revolution([(-.022, R - .055), (-.030, R - .045), (-.030, R - .020), (-.022, R - .010), (.62, R - .010), (.62, R - .055)], 48, EXT, ferme=True, seuil=40).T(tra(SORTIE_X, s, 0)))
    for c in (1, -1):
        for q in P:
            p = p + sur_ventre(q, c)
    p.angle = 30.0; return p


def goulotte_ventre():
    """Goulotte d'evacuation du cote droit : tube coupe en biais, embouche evasee dans le compartiment, volet papillon, platine et bride vissees au capot, bord arrondi du trou."""
    g = GOUL; th, ph = math.radians(g["pente"]), math.radians(g["lacet"]); u = np.array([math.sin(ph) * math.cos(th), -math.sin(th), -math.cos(ph) * math.cos(th)]); o = np.array([g["x"], y_bas(g["x"], A_S - g["a"]), g["a"]]); R, e = g["R"], .06
    b = norme(np.array([0, -1.0, 0]) + u[1] * u); l = np.cross(u, b); n = 44; F = np.linspace(0, 2 * math.pi, n, endpoint=False); k = math.tan(math.radians(g["coupe"]))
    anneau = lambda r, t, biais_=0.0: np.array([o + u * (t + biais_ * r * math.cos(q)) + r * (math.cos(q) * b + math.sin(q) * l) for q in F])
    T0 = ((-4.72, .24), (-4.66, .15), (-4.54, .05), (-4.36, 0), (-2.6, 0), (-1.0, 0)); p = tole([anneau(R + d, t) for t, d in T0] + [anneau(R, g["bout"], k)], [anneau(R + d - e, t - .03 * (d > 0)) for t, d in T0] + [anneau(R - e, g["bout"], k)], EXT, "noir_brillant", EXT, ferme=True)
    # volet papillon entrouvert, son axe et son levier
    c = o + u * -2.05; m = norme(math.cos(.95) * u + math.sin(.95) * b); p = p + revolution([(-.025, 0), (-.025, R - e - .05), (.025, R - e - .05), (.025, 0)], 30, "alu_brut").T(repere(c, m)) + tige(-R - .12, R + .34, .075, 10, "acier_usine").T(repere(c, l)) + bloc(enveloppe([(0, 0, .16), (.85, 0, .11)], 14), .20, .28, .02, "alu_brut").T(repere(c + l * R, l, -b))
    # platine collee sous la peau autour du trou, bride et ses deux jambes
    C = [tuple(q) for q in CONTOUR_GOUL]; P = rect(4.30, 6.10, .75, 10.22, A_S + 46.42); p = p + sur_ventre(extrusion(P, EP + .012, EP + .075, [rentre(C, -.03)], "composite_noir"), -1)
    t = -4.02; c = o + u * t; p = p + tube(-.22, .22, R - .01, R + .07, 36, "inox").T(repere(c, u))
    for s_ in (-1, 1):
        q = c + l * s_ * (R + .10); y0 = y_bas(q[0], A_S - q[2]) + EP + .06; p = p + boite((q[0] - .05, q[0] + .05), (y0, q[1] + .05), (q[2] - .20, q[2] + .20), "inox", .02) + bloc(rect(.62, .46, .06), 0, .06, .015, "inox").T(repere((q[0] + s_ * l[0] * .26, y0, q[2]), (0, 1, 0), (1, 0, 0))) + ecrou(.13, tige_=.06).T(repere((q[0] + s_ * l[0] * .36, y0 + .06, q[2]), (0, 1, 0)))
    # bord arrondi du trou
    p = p + sur_ventre(balaye(np.array([(x, s, .035) for x, s in C + C[:1]]), .045, 8, EXT, bouts=False, lg=30), -1); p.angle = 38.0; return p


def bord_ouverture():
    """Plaquette noire au milieu du bord avant de l'ouverture ; a chaque coin avant, equerre blanche vissee sur la face interieure de la peau."""
    s0 = A_S - KT.A_AVANT - .06; p = sur_ventre(bloc(rect(2.26, .17, .08, 0, s0 + .005), -.012, .075, .015, "noir_brillant", .010))
    w = float(KT.paroi_puits(A_S - s0 - .25)) + .34; g = s0 - .13; q = bloc(adouci([(w - 2.16, g - .92), (w + .72, g - .92), (w + .72, g + 1.75), (w, g + 1.75), (w, g), (w - 2.16, g)], [.12, .30, .12, .12, .16, .12]), EP + .012, EP + .092, .02, "soute_blanc")
    q = q + aux(ecrou(.17, tige_=.08, fin="cadmium_jaune"), [(w - 1.76, g - .65), (w + .33, g - .40), (w + .36, g + 1.35)], EP + .090)
    return p + sur_ventre(q, 1) + sur_ventre(q, -1)
