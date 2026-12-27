# Bord de l'ouverture du train avant dans la cloison pare-feu, de bas en haut a gauche (x > 0) puis de haut en bas a droite. KT.DECOUPE_CLOISON, elargie la ou les pieces mobiles y passent :
# le corps du verin (x -6,19, y -16,79 train rentre), le levier de relais au braquage de 28 deg (x -7,11, y -22,95) et les cornieres des charnieres de trappe (x 6,74).
OUV_CLOISON = [(6.95, None), (6.95, -22.60), (4.50, -22.60), (4.50, -8.80), (-4.50, -8.80), (-4.50, -16.62), (-6.42, -16.62), (-6.42, -22.80), (-7.35, -22.80), (-7.35, None)]
PASSAGES_HARNAIS = ((8.55, -8.45), (10.0, -8.0), (-8.7, -8.45))                                                         # cables du moteur vers l'EEC : hors de la largeur du puits et au-dessus du raidisseur
TUYAUX_PUITS = ((6.62, -10.84), (-6.50, -10.74))                                                                       # tuyaux des angles du plafond du puits, qui debouchent ici
FLEXIBLES_VERIN = ((-6.62, -12.95), (-6.50, -11.85))                                                                   # flexibles hydrauliques du verin


def _cote(P, d):
    """Ligne brisee P decalee de d vers sa droite, angles vifs."""
    P = np.array(P, float); D = np.diff(P, axis=0); D /= np.linalg.norm(D, axis=1)[:, None]; N = np.stack([D[:, 1], -D[:, 0]], 1); Q = [P[0] + d * N[0]] + [P[i] + d * (N[i - 1] + N[i]) / (1 + N[i - 1] @ N[i]) for i in range(1, len(P) - 1)] + [P[-1] + d * N[-1]]; return [tuple(q) for q in Q]


def _entaille(C, e=0.0):
    """Contour ferme C entaille, par le bas, du passage du train avant elargi de e : l'arc qui reste, puis les dix points de l'ouverture, de droite a gauche dans le sens direct."""
    O = OUV_CLOISON; xg, xd = O[0][0] + e, O[-1][0] - e; P = [tuple(q) for q in C]; P = P if aire(P) > 0 else P[::-1]; n = len(P); bas = lambda q: xd < q[0] < xg and q[1] < -15; i = next(k for k in range(n) if bas(P[k]) and not bas(P[k - 1])); G = [P[(i + k) % n] for k in range(n)]; k = next(k for k in range(n) if not bas(G[k])); R = G[k:]
    y = lambda x, a, b: a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]); d, g = R[0], R[-1]                              # sens direct : le bas se parcourt de x < 0 vers x > 0, R commence au bord x > 0 de l'entaille
    M = _cote([(x, -40.0 if y_ is None else y_) for x, y_ in O], e); return R + [(xd, y(xd, g, G[0]))] + M[1:-1][::-1] + [(xg, y(xg, G[k - 1], d))]


def _passe_tube(r_, fin="inox"):
    """Collerette de traversee : flasque visse et ecrou, axe z vers l'avant."""
    return revolution([(.012, 0), (.012, r_), (.075, r_), (.095, r_ - .03), (.095, 0)], 24, fin) + aux(rivet(.10), [polaire(r_ - .10, 45 + 90 * i) for i in range(4)], .095)


def _tube_de_liaison(Q):
    """Tuyau rigide qui relie par-dessus l'ouverture les deux tuyaux des angles du puits : raccords passe-cloison, coudes et colliers."""
    (xg, yg), (xd, yd) = TUYAUX_PUITS; P = coude([(xg, yg, .55), (xg, yg, 1.02), (xg, -8.1, 1.02), (5.75, -7.62, .86), (-4.55, -7.62, .86), (-5.22, -8.25, 1.02), (-5.22, -10.1, 1.02), (xd, yd, 1.02), (xd, yd, .55)], .42); P = np.array(P); p = balaye(P, .16, 12, "inox"); L = longueur(P)
    for x, y in TUYAUX_PUITS:
        p = p + (_passe_tube(.50) + six_pans(.62, .24, fin="inox", deux_faces=True).T(tra(0, 0, .09)) + raccord(.175, "inox", .55).T(tra(0, 0, .30))).T(tra(x, y))
    for f in (.24, .42, .62):
        a, t = au_long(P, f * L[-1]); p = p + collier(a, t, .16, (0, 0, -1), "gaine_noire", l=.40, lp=.60, ep=.07)
    return p.T(Q)


def _coupleur():
    """Coupleur hydraulique auto-obturant et son capuchon, axe z vers l'avant."""
    p = _passe_tube(.46) + six_pans(.70, .30, fin="inox", deux_faces=True).T(tra(0, 0, .09)) + revolution([(.36, 0), (.36, .30), (.40, .34), (.86, .34), (.90, .30), (.90, 0)], 24, "acier_usine")
    p = p + somme([revolution([(z - .03, .33), (z - .02, .365), (z + .02, .365), (z + .03, .33)], 24, "acier_usine", ferme=True) for z in (.50, .62, .74)])
    return p + revolution([(.86, 0), (.86, .36), (.89, .39), (1.24, .39), (1.29, .34), (1.29, 0)], 20, "rouge_vif", seuil=30) + revolution([(1.27, 0), (1.27, .13), (1.36, .13), (1.38, .11), (1.38, 0)], 12, "inox")


def cloison_pare_feu():
    """Tole inox a l'arriere du compartiment, ouverte au passage du train avant ; raidisseurs, passages de cables et raccords des tuyaux du puits."""
    from pieces_capot import section
    C = section(K.S_CLOISON, 96); c = rentre([tuple(q) for q in C], .30); Q = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, A_S - K.S_CLOISON], [0, 0, 0, 1.0]])
    p = extrusion(_entaille(c), -.06, 0, trous=[cercle(x, y, .49, 24)[::-1] for x, y in TUYAUX_PUITS] + [cercle(x, y, .40, 24)[::-1] for x, y in FLEXIBLES_VERIN], fin="cloison").T(Q); r = rentre(c, .10); s = rentre(c, 1.1)
    R, S = _entaille(r, .45), _entaille(s, .45); a, b = len(R) - 9, len(S) - 9                                               # cadre de rive, interrompu par l'ouverture : on garde l'arc, sans les bords de l'entaille
    p = p + extrusion([R[-1]] + R[:a] + (S[:b][::-1] + [S[-1]]), 0, .10, fin="primaire_vert").T(Q)
    for x in (-14.5, 0, 14.5):
        h = 13.6 if x else 15.2
        if x == 0:
            p = p + bloc(rect(1.4, h - 12.2, .1, 0, (h + 12.2) / 2), 0, .7, .06, "cloison").T(Q)
        else:
            p = p + bloc(rect(1.4, 6.0, .1, x * .88, -21.0 + 6.0), 0, .7, .06, "cloison").T(Q)
    for y, x0 in ((12.2, .8), (-10.0, 7.35)):
        for c_ in (-1, 1):
            p = p + bloc(rect(20.8 - x0, 1.2, .1, c_ * (20.8 + x0) / 2, y), 0, .6, .06, "cloison").T(Q)
    # renfort plie autour de l'ouverture du train avant : trois bandes ; il laisse la place aux ferrures des pattes de la jambe et a la semelle du relais de direction
    O = OUV_CLOISON; bf, hf = -16.74, -13.58                                                                                # bas et haut des ferrures A
    for T in ([(O[0][0], -23.35), O[1], O[2], (O[2][0], bf)], [(O[2][0], hf), O[3], O[4], (O[4][0], hf)], [(O[6][0], bf), (O[6][0], -21.38)]):
        p = p + extrusion(_cote(T, .62)[::-1] + _cote(T, .02), -.02, .09, fin="primaire_vert").T(Q); M_ = np.array([(*q, 0) for q in _cote(T, .34)]); L = longueur(M_); n = max(2, int(L[-1] / 1.15))
        for i in range(n):
            q = au_long(M_, (i + .5) / n * L[-1])[0]; p = p + rivet(.11).T(Q @ tra(q[0], q[1], .09))
    # caisson d'appui de la semelle du relais de direction, dont la face est a a -74,10
    x, y = KT.RELAIS_P[:2]; e = .10; p = p + bloc(adouci([(x - 1.85 - e, y - .80 - e), (x - .92, y - .80 - e), (x - .92, y + .40), (x + .90 + e, y + .40), (x + .90 + e, y + 1.62 + e), (x - 1.85 - e, y + 1.62 + e)], [.2, .1, .1, .1, .2, .2]), -.02, .745, .05, "cloison").T(Q)
    # passages : presse-etoupes
    for x, y, r_ in ((12.4, -3.4, 1.45), (12.0, 12.5, .95), (14.9, 10.7, .92), (9.4, 13.4, .75), (-3.9, 12.7, .8), (2.3, 13.3, .8), (-6.2, -8.6, .65), (12.9, 8.9, .45), (11.8, 8.6, .45), (17.0, -18.9, 1.0), (17.4, -16.6, .95), (18.6, -17.9, .55), (14.6, 5.4, .55), (12.3, -8.0, .42), (-13.5, 6.0, .5), (-9.6, 7.2, .6)) + tuple((*q, .30) for q in PASSAGES_HARNAIS):
        p = p + revolution([(0, r_ + .35), (.08, r_ + .35), (.10, r_ + .28), (.10, r_ + .10), (.38, r_ + .04), (.38, r_ - .10)], 24, "inox").T(Q @ tra(x, y))
    p = p + _tube_de_liaison(Q) + somme([_coupleur().T(Q @ tra(x, y)) for x, y in FLEXIBLES_VERIN])
    P = np.array(r); L = longueur(np.vstack([P, P[:1]])); n = 60
    for i in range(n):
        q, t = au_long(np.vstack([np.c_[P, np.zeros(len(P))], np.r_[P[0], 0][None]]), (i + .5) / n * L[-1]); m = np.array([-t[1], t[0]])
        if not (O[-1][0] - .75 < q[0] < O[0][0] + .75 and q[1] < 0) and not (-10.2 < q[0] < -7.0 and q[1] < 0):
            p = p + rivet(.13).T(Q @ tra(q[0] + m[0] * .5, q[1] + m[1] * .5, .10))
    return p

