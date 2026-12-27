# Conduit derriere la couronne : station, hauteur du centre, demi-largeur, demi-hauteur ; paroi interieure, d'apres l'ecorche du PIM. Au-dela de s = 23, _forme_conduit().
CONDUIT = [(16.0, -17.35, 8.6, 3.05), (23.0, -17.55, 8.0, 3.55)]
S_BAC = (42.35, 52.62)                             # bac inferieur du plenum : bord avant du toit coupe, paroi arriere
Q_PLAN = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, A_S], [0, 0, 0, 1.0]])      # contour (x, s) -> repere commun, extrusion suivant y
Q_COUPE = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, A_S], [0, 0, 0, 1.0]])     # contour (x, y) -> repere commun, extrusion suivant s


def plancher(s):
    """Plancher interieur du conduit. Il remonte devant le puits du train avant : pour a < -44, rien sous y = -15,2 (tete de jambe, came et leviers de direction) ; sous le plenum il gagne encore 0,4 in, car les galets de direction montent a y -15,03 vers a -53 au braquage de 28 deg."""
    if s > 43.2:
        return -15.03 + .41 * min(1, (s - 43.2) / 5.0)
    s0, y0, p, l1, y3, l2 = 30.0, -21.13, .80, 2.6, -15.03, 3.6; s1, y1, y2 = s0 + l1, y0 + p * l1 / 2, y3 - p * l2 / 2; s2 = s1 + (y2 - y1) / p; s3 = s2 + l2
    return y0 if s <= s0 else y0 + p * (s - s0) ** 2 / (2 * l1) if s < s1 else y1 + p * (s - s1) if s <= s2 else y3 - p * (s3 - s) ** 2 / (2 * l2) if s < s3 else y3


def _doux(s, S, Y):
    """Interpolation cubique monotone (Fritsch et Carlson) : passe par les memes points que la ligne brisee, sans aretes."""
    S, Y = np.asarray(S, float), np.asarray(Y, float)
    if s <= S[0] or s >= S[-1]:
        return float(Y[0] if s <= S[0] else Y[-1])
    h = np.diff(S); m = np.diff(Y) / h; d = np.zeros(len(S)); q = m[:-1] * m[1:] > 0; w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]
    d[1:-1][q] = ((w1 + w2)[q]) / (w1[q] / m[:-1][q] + w2[q] / m[1:][q]); d[0], d[-1] = m[0], m[-1]
    i = int(np.searchsorted(S, s) - 1); t = (s - S[i]) / h[i]; return float(Y[i] * (1 + 2 * t) * (1 - t) ** 2 + h[i] * d[i] * t * (1 - t) ** 2 + Y[i + 1] * t * t * (3 - 2 * t) + h[i] * d[i + 1] * t * t * (t - 1))


def _forme_conduit(s):
    """Demi-largeur, plancher, rayon du toit autour de l'axe du moteur, hauteur minimale du toit sous l'axe, rayons des coins bas et haut."""
    f = lambda S, Y: _doux(s, S, Y)                                                                          # toit : a plat devant l'arceau (la gaine rouge passe dessus), puis en selle sous l'arceau du bati et sous le cone du plenum
    T = [28.0, 31.0, 32.6, 34.5, 35.1, 35.66, 36.15, 36.6, 37.5, 38.6, 40.0, 42.4]
    return f([28, 32, 35.66, 38.6, 40], [7.78, 7.64, 7.62, 7.45, 7.30]), plancher(s), f(T, [13.76, 13.40, 12.74, 12.72, 13.10, 13.12, 12.95, 12.40, 11.40, 10.74, 10.56, 10.58]), f(T, [13.76, 13.40, 12.74, 12.72, 12.10, 10.95, 10.50, 10.0, 9.30, 8.64, 8.42, 8.42]), f([28, 32, 37, 40], [1.7, 1.1, .9, .75]), f([28, 32.6, 38], [1.5, .8, .5])


def toit(x, s, d=0.0):
    _, _, R, m, _, _ = _forme_conduit(s); a, b = math.sqrt(max((R - d) ** 2 - x * x, 0)), m - d; return -(a + b + math.hypot(a - b, .30)) / 2      # plus grand des deux, pli arrondi


def _anneau_conduit(s, d=0.0):
    """Coupe du conduit en 64 points appaires d'une station a l'autre : 4 quarts (milieu du flanc, coin, milieu du toit ou du plancher)."""
    w, yb, R, m, rb, rt = _forme_conduit(s); w, yb, rb, rt = w + d, yb - d, rb + d, rt + d; ym = (yb + toit(w, s, d)) / 2
    bez = lambda a, b, c: [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * b[0] + t * t * c[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * b[1] + t * t * c[1]) for t in (0, .22, .5, .78, 1)]
    h = toit(w, s, d); q1 = [(w, ym + (h - rt - ym) * k) for k in (0, .4, .8)] + bez((w, h - rt), (w, h), (w - rt, toit(w - rt, s, d))) + [((w - rt) * k, toit((w - rt) * k, s, d)) for k in (.90, .78, .64, .50, .36, .23, .11, 0)]
    q4 = [((w - rb) * k, yb) for k in (0, .11, .23, .36, .50, .64, .78, .90)] + bez((w - rb, yb), (w, yb), (w, yb + rb)) + [(w, ym + (yb + rb - ym) * k) for k in (.8, .4)]
    haut = q1 + [(-x, y) for x, y in q1[:-1][::-1]]; bas = [(-x, y) for x, y in q4[::-1]][:-1] + q4
    return np.array(haut + bas)


def _comme(P, Z):
    """Reechantillonne le contour dense P aux memes fractions de quart que l'anneau Z (64 points)."""
    P = np.asarray(P, float); P = np.roll(P, -int(np.argmax(P[:, 0])), 0); X = np.vstack([P, P[:1]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; g = int(np.argmin(X[:, 0]))
    z = lambda a, b: float(np.interp(0, *(np.array(t)[np.argsort(X[a:b, 0], kind="stable")] for t in (X[a:b, 0], L[a:b])))); c = [0.0, z(0, g + 1), L[g], z(g, len(X)), L[-1]]; n = len(Z) // 4; W = np.vstack([Z, Z[:1]]); u = []
    for k in range(4):
        l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(W[k * n:(k + 1) * n + 1], axis=0), axis=1))]; u.append(c[k] + (c[k + 1] - c[k]) * l[:-1] / l[-1])
    u = np.concatenate(u); return np.stack([np.interp(u, L, X[:, k]) for k in (0, 1)], 1)


S_CONDUIT = (28.0, 29.9, 30.8, 31.65, 32.15, 32.6, 33.5, 34.5, 34.8, 35.1, 35.66, 35.9, 36.15, 36.38, 36.6, 36.85, 37.1, 37.45, 37.8, 38.2, 38.6, 39.3, 40.0, 40.7, 42.4, 43.2, 48.2)


def gaine_conduit(d, fin, s0, s1):
    """Volume du conduit, paroi interieure grossie de d, de la couronne (s0) au fond du bac du plenum (s1)."""
    Z = _anneau_conduit(28.0, d); x = _comme(_rect_sup(0, CONDUIT[0][1], CONDUIT[0][2] + d, CONDUIT[0][3] + d, 16.0, 720)[:, :2], Z); y = _comme(K.contour_prise(K.COL, 720, .10 + d), Z); n = len(Z)
    S = [np.c_[y, np.full(n, A_S - s0)]] + [np.c_[y + (x - y) * t, np.full(n, A_S - s)] for s, t in ((11.2, .12), (13.0, .5), (14.6, .86))]
    S += [np.c_[_comme(_rect_sup(0, y_, a + d, b + d, s, 720)[:, :2], Z), np.full(n, A_S - s)] for s, y_, a, b in CONDUIT] + [np.c_[_anneau_conduit(s, d), np.full(n, A_S - s)] for s in S_CONDUIT + (s1,)]; return loft(S, fin, bouts=(True, True))


def section_conduit(s):
    P = _anneau_conduit(s); x, y = P[:, 0], P[:, 1]; return abs(float(x @ np.roll(y, -1) - y @ np.roll(x, -1))) / 2


def _rampe(t=0.0, h=0.0):
    """Repere pose sur la partie plane du plancher montant : x en travers, y le long de la montee, z vers l'interieur du conduit ; t : le long de la montee depuis le milieu."""
    s = 34.86; u = norme((0, .80, -1.0)); n = norme((0, 1.0, .80)); return repere(np.array(ps(0, plancher(s), s)) + u * t + n * h, n, (1, 0, 0))


def de_objet(o):
    """Relit un objet booleen comme une Piece (repere H, pouces), avec ses UV et ses finitions, puis le retire de la scene."""
    me = o.data; uv = me.uv_layers.active.data; p = Piece(); M = np.linalg.inv(np.diag([IN, IN, IN, 1.0]) @ VERS_BLENDER); X = np.array([v.co[:] for v in me.vertices])
    p.ajoute((np.c_[X, np.ones(len(X))] @ M.T)[:, :3], [tuple(q.vertices) for q in me.polygons], [[tuple(uv[k].uv) for k in q.loop_indices] for q in me.polygons], [me.materials[q.material_index].name for q in me.polygons]); jette(o); return p


def conduit_admission():
    """Conduit d'air sous le moteur, de la couronne jusqu'au plenum : son plancher remonte devant le puits du train avant et son toit epouse le moteur. Rend le conduit et ses brides."""
    from pieces_capot import tole
    f, g = "composite_int", "interieur_noir"; KW = dict(souder=0); sc = K.S_COL + .09
    o = objet(gaine_conduit(.12, f, sc, S_BAC[1]), "CONDUIT_ADMISSION", **KW); i = objet(gaine_conduit(0, f, sc - .3, S_BAC[1] - .12), "dedans", **KW)
    c = objet(boite((-9.0, 9.0), (-13.45, -4.0), (A_S - 54.0, A_S - S_BAC[0]), f), "haut", **KW)                              # au droit du plenum, le conduit n'est plus qu'un bac ouvert
    b = objet(extrusion(rect(12.4, 5.3, .25), -.5, .5, fin=g).T(_rampe()), "volet", **KW)                                       # logement du volet de derivation
    booleen(o, [i, c, b]); jette(i, c, b); nettoie(o, .12)
    p = Piece(); s, y, a, b = CONDUIT[1]                                                                                    # bride avant ; bandeau au bout du toit, contre le plenum
    p = p + loft([_rect_sup(0, y, a + .12 + k, b + .12 + k, s + ds, 60) for k, ds in ((0, -.35), (.35, -.30), (.35, .30), (0, .35))], f)
    A = lambda s, d: [(x, y_, A_S - s) for x, y_ in _anneau_conduit(s, d)[1:30]]
    p = p + tole([A(41.72, .125), A(41.75, .20), A(42.27, .20), A(42.30, .125)], [A(s, .095) for s in (41.72, 41.75, 42.27, 42.30)], f)
    return o, p


def _derivation():
    """Chambre de derivation du separateur : elle prolonge le conduit tout droit sous le plancher montant ; paroi arriere devant l'ouverture du train."""
    f = "composite_int"; S = []
    for s, e in ((28.75, .05), (28.85, 0), (29.9, 0), (31.0, 0), (32.6, 0), (34.5, 0), (36.0, 0), (37.1, 0), (38.0, 0), (39.0, 0), (40.12, 0), (40.30, .18)):
        w = _forme_conduit(s)[0] + .195 - e; y0, y1 = -21.42 + e, plancher(s) - .12 + (1.05 if s < 36 else 1.05 - .16 * (s - 36)) - e; S.append([(x, y, A_S - s) for x, y in adouci([(w, y0), (w, y1), (-w, y1), (-w, y0)], [.75, .10, .10, .75], 19)])
    o = objet(loft(S, f, bouts=(True, True), lg=60), "derivation", souder=0); d = objet(gaine_conduit(.095, f, K.S_COL + .09, S_BAC[1]), "conduit", souder=0); booleen(o, [d]); jette(d); nettoie(o, .4); return o


CHEMIN_SORTIE = {1: ((7.55, -18.45, 37.6), (9.3, -18.52, 37.75), (11.3, -19.10, 39.2), (12.5, -20.2, 42.0), (12.75, -21.0, 45.5), (12.6, -21.15, 50.0), (12.35, -21.2, 54.0), (12.25, -21.2, 58.2), (11.8, -21.2, 60.9), (11.5, -21.6, 62.8), (11.40, -22.6, 64.05), (11.40, -23.95, 64.50)),
                 -1: ((-7.55, -18.45, 37.6), (-9.4, -18.47, 37.8), (-11.7, -18.80, 39.2), (-13.4, -19.8, 41.8), (-13.85, -20.75, 45.0), (-13.8, -21.0, 51.0), (-13.55, -21.1, 56.6), (-12.7, -21.15, 60.2), (-11.7, -21.6, 62.8), (-11.40, -22.6, 64.05), (-11.40, -23.95, 64.50))}
R_SORTIE = 1.65


def _bague(P, d0, l, r, ep, fin, n=40):
    """Bande d'epaisseur ep serree sur la gaine P (rayon r), de largeur l, centree a l'abscisse d0 : elle suit la courbe de la gaine, memes anneaux inclines."""
    P = np.asarray(P, float); L = longueur(P); d = np.diff(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; T = np.vstack([d[:1], d[1:] + d[:-1], d[-1:]]); T /= np.linalg.norm(T, axis=1)[:, None]; a, b = d0 - l / 2, d0 + l / 2; M = [(float(k), r + ep) for k in L if a + .05 < k < b - .05]; c = .02
    D = [(a, r * .985)] + ([(a, r + ep - c), (a + c, r + ep)] + M + [(b - c, r + ep), (b, r + ep - c)] if ep > .1 else [(a, r + ep)] + M + [(b, r + ep)]) + [(b, r * .985)]; S = []
    for k, R in D:
        q = np.array([np.interp(k, L, P[:, m]) for m in range(3)]); t = norme(np.array([np.interp(k, L, T[:, m]) for m in range(3)])); x = norme(np.array([0, 1.0, 0]) - t[1] * t); y = np.cross(t, x); S.append([q + R * (math.cos(w) * x + math.sin(w) * y) for w in np.linspace(0, 2 * math.pi, n, endpoint=False)])
    return loft(S, fin, lg=30)


def _collier_plat(P, d0, r, tete, l=.36, ep=.04):
    """Collier plat a vis tangente : bande et cage de la vis."""
    a, t = au_long(P, d0); h = bloc(rect(l + .06, .52, .04), -.03, .20, .025, "inox").T(repere((r + ep, 0, 0), (1, 0, 0), (0, 0, 1))) + tige(-.40, .36, .105, 12, "inox").T(repere((r + ep + .10, 0, 0), (0, 1, 0))) + six_pans(.27, .13, fin="inox", deux_faces=True).T(repere((r + ep + .10, .36, 0), (0, 1, 0)))
    return _bague(P, d0, l, r, ep, "inox") + h.T(repere(a, t, tete))


def _collier_coussine(P, d0, r, patte, l=.70, lp=.60, ep=.12, dos=0.0):
    """Collier coussine d'une gaine : bande de caoutchouc, feuillard et patte vissee sur un support d'epaisseur dos."""
    a, t = au_long(P, d0); q = _bague(P, d0, l, r, ep, "gaine_noire") + _bague(P, d0, l * .40, r + ep - .02, .055, "inox")
    q = q + (bloc(rect(lp + .12, .14, .03, r + ep + lp / 2 - .04), -l * .30, l * .30, .015, "inox", bas=.015) + ecrou(.17, tige_=.10).T(repere((r + ep + lp * .62, .07, 0), (0, 1, 0))) + tige(0, .10, .15, 10, "inox").T(repere((r + ep + lp * .62, -.07 - dos, 0), (0, -1, 0)))).T(repere(a, t, patte)); return q


def sorties_separateur():
    """Derivation du separateur inertiel : la chambre sous le conduit et ses deux gaines, qui contournent le puits du train et finissent evasees dans les trous ronds du ventre."""
    from pieces_capot import y_bas, tole, SORTIE_X, SORTIE_A, SORTIE_R
    f, g = "composite_int", "interieur_noir"; p = de_objet(_derivation()); X = repere(ps(0, -18.2, 40.30), (0, 0, -1), (1, 0, 0))
    for x in (-5.2, -2.6, 0, 2.6, 5.2):                                                                                     # raidisseurs de la paroi arriere
        p = p + bloc(rect(.30, 5.2, .10, 0, -.15), -.04, .22, .04, f).T(X @ tra(x))
    p = p + aux(rivet(.10), [(x, y) for y in (-2.86, 2.62) for x in np.arange(-6.5, 6.6, 1.3)], 0).T(X)
    for c in (1, -1):
        for s in np.arange(29.6, 36.0, 1.05):                                                                               # rivets du rebord colle contre les flancs du conduit
            w = _forme_conduit(float(s))[0] + .195; p = p + rivet(.10).T(repere(ps(c * w, plancher(float(s)) + .55, s), (c, 0, 0)))
        P = allege(souple([V(*q) for q in CHEMIN_SORTIE[c]], .55), 7.0, 5.0); L = longueur(P); T = np.zeros_like(P); d = np.diff(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; T[0], T[-1] = d[0], d[-1]; T[1:-1] = d[1:] + d[:-1]; T /= np.linalg.norm(T, axis=1)[:, None]
        T[0] = (c, 0, 0); T[-1] = (0, -1, 0); n = 40; x = np.array([0, 1.0, 0]); A, B = [], []
        for q, t, l in zip(P, T, L):
            x = norme(x - (x @ t) * t); y = np.cross(t, x); r = R_SORTIE + .40 * max(0, 1 - (L[-1] - l) / 2.4) ** 1.6; C = lambda r: np.array([q + r * (math.cos(a) * x + math.sin(a) * y) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]); A.append(C(r)); B.append(C(r - .06))
        u = [norme((v[0] - P[-1][0], 0, v[2] - P[-1][2])) for v in A[-1]]                                                   # dernier anneau : suit la peau, dans la bague de la sortie
        for R_, G in ((SORTIE_R - .075, A), (SORTIE_R - .135, B)):
            G.append(np.array([(c * SORTIE_X + R_ * v[0], y_bas(c * SORTIE_X + R_ * v[0], A_S - SORTIE_A - R_ * v[2]) + .20, SORTIE_A + R_ * v[2]) for v in u]))
        p = p + tole(A, B, f, g, f, ferme=True); pte = (_forme_conduit(39.7)[0] - _forme_conduit(35.5)[0]) / 4.2; M = repere(np.array([c * (_forme_conduit(37.6)[0] + .195), *P[0][1:]]), norme((c, 0, pte))); r_ = R_SORTIE + .02      # la paroi se resserre vers l'arriere
        p = p + revolution([(-.08, r_ + .52), (.08, r_ + .52), (.10, r_ + .50), (.12, r_ + .08), (.62, r_ + .04), (.62, r_ - .04)], 44, f, seuil=30).T(M) + aux(chc(.15), [polaire(r_ + .33, 60 * i + 30) for i in range(6)], .10).T(M)      # collerette vissee
        for d0 in (5.6, 25.2):                                                                                              # manchettes souples, qui suivent la gaine, et leurs colliers
            p = p + _bague(P, d0, 1.9, R_SORTIE, .06, "caoutchouc_noir")
            for k in (-.64, .64):
                p = p + _collier_plat(P, d0 + k, R_SORTIE + .06, (c * .6, -.8, 0))
    # appuis : a droite, patte sous le condenseur ; a gauche, patte contre le radiateur d'huile
    d_ = float(np.interp(55.6, A_S - P[:, 2], L)); a, t = au_long(P, d_); p = p + _collier_coussine(P, d_, R_SORTIE, (0, 1, 0), dos=.08)      # P : gaine droite ; equerre rivetee sous le condenseur
    p = p + boite((a[0] - .15, a[0] - .07), (a[1] + R_SORTIE + .24, -17.90), (a[2] - .24, a[2] + .24), "inox", .015) + boite((a[0] - .15, a[0] + .95), (-17.965, -17.885), (a[2] - .24, a[2] + .24), "inox", .015) + aux(rivet(.09), [(a[0] + .42, a[2]), (a[0] + .75, a[2])], 0).T(np.array([[1, 0, 0, 0], [0, 0, -1, -17.965], [0, 1, 0, 0], [0, 0, 0, 1.0]]))
    P = allege(souple([V(*q) for q in CHEMIN_SORTIE[1]], .55), 7.0, 5.0); d_ = float(np.interp(58.2, A_S - P[:, 2], longueur(P))); a, _ = au_long(P, d_); R_ = _repere_radiateur(); w, v = R_[:3, 2], R_[:3, 1]      # gaine gauche ; w, v : travers et hauteur du radiateur
    yj = float((R_[:3, 3] - a) @ v) - RAD["h"] / 2 - .15; p = p + _collier_coussine(P, d_, R_SORTIE, tuple(w), dos=.08)                                                     # yj : dessous de la joue basse du radiateur
    Z = bloc([(1.96, .07), (2.92, .07), (2.92, yj - .08), (3.62, yj - .08), (3.62, yj), (2.84, yj), (2.84, .15), (1.96, .15)], -.24, .24, .015, "inox", bas=.015); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = w, v, np.cross(w, v), a
    p = p + Z.T(M) + somme([rivet(.09).T(repere(a + w * k + v * (yj - .08), -v)) for k in (3.12, 3.42)])
    p.angle = 38.0; return p


def separateur():
    """Deux volets du separateur inertiel : l'un le long du toit, l'autre couche dans le plancher montant ou il ferme la derivation ; axes, verin electrique et tringlerie, a gauche."""
    f = "alu_brut"; X = lambda y, s: repere(ps(0, y, s), (1, 0, 0), (0, 0, -1)); p = Piece(); q = Piece(); xv = 9.0
    c = [(-.25, .18), (.1, .22), (4.3, .08), (4.3, -.04), (.1, -.10), (-.25, -.06)]; y1, s1 = -13.15, 32.75
    p = p + extrusion(c, -6.95, 6.95, fin=f).T(X(y1, s1) @ rot("Z", -7)) + tige(-7.9, xv + .22, .16, 10, "acier_usine").T(X(y1, s1))
    p = p + bloc(rect(12.24, 5.14, .20), -.085, .02, .02, f, bas=.02).T(_rampe()) + aux(rivet(.09), [(x, y) for y in (-2.25, 2.35) for x in np.arange(-5.6, 5.7, 1.4)], .02).T(_rampe())
    p = p + somme([tige(x - .55, x + .55, .17, 10, "acier_usine").T(_rampe(-2.62, .12) @ rot("Y", 90)) for x in (-5.0, -1.7, 1.7, 5.0)]) + tige(-7.9, xv + .22, .10, 10, "acier_usine").T(_rampe(-2.62, .12) @ rot("Y", 90))
    # verin, le long du flanc gauche du conduit, devant l'arceau du bati
    b, a = V(xv, y1 - 1.9, s1), V(xv, -15.30, 24.35); d = norme(b - a); L = float(np.linalg.norm(b - a))
    q = q + revolution([(0, 0), (0, .72), (.1, .80), (4.2, .80), (4.3, .72), (4.3, .42), (7.0, .40), (7.05, .3), (7.05, .19), (L, .19)], 24, "anodise_noir").T(repere(a, d)) + bloc(rect(2.6, 1.5, .2), .3, 1.5, .08, "anodise_noir").T(repere(a + d * 1.6, (0, 1, 0), d))
    for w in (a, b):
        q = q + (tige(-.5, .5, .22, 12, "acier_usine") + ecrou(.24).T(tra(0, 0, .5))).T(repere(w, (1, 0, 0)))
    q = q + bloc(rect(1.2, 1.4, .3), -1.02, -.45, .05, "alu_brut").T(repere(a, (1, 0, 0), (0, 0, 1))) + connecteur(.32, 1.0, "acier_usine", "gaine_noire", 14, .7).T(repere(a + d * .4 + np.array([0, 1.5, 0]), (0, .3, -1)))
    h = (_rampe(-2.62, .12) @ np.array([0, 0, 0, 1.0]))[:3]; h[0] = xv; m = h + norme((0, 1.0, -.30)) * 1.75
    lev = lambda e, v, l: bloc(enveloppe([(0, 0, .42), (0, l, .30)], 16), -.12, .12, .03, "acier_usine").T(repere(e, (1, 0, 0), np.cross(norme(v), (1, 0, 0))))
    q = q + lev(V(xv, y1, s1), (0, -1, 0), 1.9) + lev(h, m - h, 1.75) + balaye([b + np.array([.24, 0, 0]), m + np.array([.24, 0, 0])], .13, 8, "acier_usine")
    for w in (b, m):
        q = q + (revolution([(-.12, .17), (-.12, .27), (.12, .27), (.12, .17)], 14, "acier_usine", ferme=True) + ecrou(.17, tige_=.08).T(tra(0, 0, .12))).T(repere(w + np.array([.24, 0, 0]), (1, 0, 0)))
    for y_, s_ in ((y1, s1), (h[1], A_S - h[2])):                                                                            # paliers des axes, sur le flanc
        w = _forme_conduit(s_)[0] + .12; q = q + (revolution([(-.05, .42), (.10, .42), (.14, .34), (.30, .30), (.30, .16)], 18, "alu_brut") + aux(ecrou(.12), [polaire(.52, 120 * i + 90) for i in range(3)], .03) + bloc(cercle(0, 0, .66, 20), -.05, .04, .015, "alu_brut")).T(repere(V(w + (.075 if y_ < -16 else 0), y_, s_), (1, 0, 0)))
    return p, q
