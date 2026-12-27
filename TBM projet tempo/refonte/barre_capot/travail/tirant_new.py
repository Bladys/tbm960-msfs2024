S_TIRANT, Y_TIRANT, FUT_TIRANT, COURSE_TIRANT = 64.5, -1.10, 19.40, 4.60          # [V] pivot sur la porte : l'axe du tirant, triangule sur six images, y perce la porte ouverte ; longueur du tube haut, course [E] (la bague du tube bas est a 5,7 in de son bout)
S_AGRAFE, Y_AGRAFE, H_AGRAFE = 46.8, -2.49, 1.25                                    # [V] 934 : agrafe noire qui retient le tirant replie ; axe de la barre rangee a 1,25 in sous la peau : elle passe devant le raidisseur du bas
R_CROCHET, R_HAUT, R_BAS = .14, .1775, .1925                                        # [V] tige verte 0,28 in ; tubes 0,355 et 0,385 in : 865, 873, 874, 876, 877, 854
SORTIE = ((90, 2.6, 1.05), (94, -.25, .75), (98, 0.0, 0.0))                          # fin du depliage : (image, degres avant l'accrochage, pouces de retrait de la tige) ; calcule pour que le crochet entre dans la bouche et descende dans son trou sans toucher (barre_capot/outils/trajet0.py)


def _tirant(c):
    """Geometrie du tirant : axe du pivot, direction rangee, angle, course, temps du mouvement, et passage du repere « porte ouverte » au repere range. Le pied est le bas du crochet, pose au fond du gros tube blanc du bati (pieces_bati.crochet_noeud)."""
    from pieces_bati import _struts, crochet_noeud
    l0 = abscisse(S_TIRANT, y=Y_TIRANT); q = pt(S_TIRANT, l0, c, 1.42); o = tourne_porte(q, c, OUVERTURE_PORTE); N = _struts(c)["noeud"]; F, G, E = crochet_noeud(c); L = float(np.linalg.norm(F - o)); replie = L - COURSE_TIRANT; u = (F - o) / L
    d0 = norme(pt(S_AGRAFE, abscisse(S_AGRAFE, y=Y_AGRAFE), c, H_AGRAFE) - q)                                                     # direction rangee, vers l'agrafe
    w = tourne_porte(np.array([q, q + u]), c, -OUVERTURE_PORTE); d1 = norme(w[1] - w[0]); ax = norme(np.cross(d0, d1)); ang = math.degrees(math.acos(float(np.clip(d0 @ d1, -1, 1)))); course = COURSE_TIRANT

    def range_(X):
        X = np.atleast_2d(tourne_porte(np.atleast_2d(np.asarray(X, float)), c, -OUVERTURE_PORTE)) - q; a = math.radians(-ang)
        X = X * math.cos(a) + np.cross(ax, X) * math.sin(a) + np.outer(X @ ax, ax) * (1 - math.cos(a)); return X + q - d0 * course
    # quart de tour : barre rangee, le crochet se couche contre la porte, pointe vers la charniere
    X = range_(np.array([F, G])); h = X[1] - X[0]; h = norme(h - (h @ d0) * d0); s_ = A_S - X[0][2]; l_ = abscisse(s_, y=float(X[0][1])); w = pt(s_, l_ - .5, c) - pt(s_, l_ + .5, c); w = norme(w - (w @ d0) * d0); vrille = math.degrees(math.atan2(float(np.cross(h, w) @ d0), float(h @ w)))
    temps = dict(temps=([(70, 0.0)] + [(i, (ang - a) / ang) for i, a, _ in SORTIE], [(70, 0.0)] + [(i, (course - r) / course) for i, _, r in SORTIE]), vrille=vrille)
    return dict(q=q, ax=ax, d0=d0, ang=ang, L=L, course=course, F=F, u=u, range_=range_, n=normale(S_TIRANT, l0, c), replie=replie, bouche=np.array(N[0], float), vers=norme(np.array(N[1], float) - np.array(N[0], float)), G=G, E=E, temps=temps)


def _rivet(r=.065, h=.045, n=10, fin="alu_brut"):
    """Tete de rivet ronde, base en z = 0."""
    return revolution([(-.01, r), (.008, r), (h * .62, r * .80), (h, r * .36), (h, 0)], n, fin, seuil=70)


def _serti(p, d, x, l=.27, fin="alu_brut"):
    """Manchon d'aluminium serti, ovale, deux empreintes de pince ; centre p, axe d, grand cote suivant x."""
    k = l / .27; return revolution([(-.135 * k, .030), (-.135 * k, .058), (-.12 * k, .068), (-.075 * k, .068), (-.055 * k, .054), (-.02 * k, .054), (0, .068), (.02 * k, .054), (.055 * k, .054), (.075 * k, .068), (.12 * k, .068), (.135 * k, .058), (.135 * k, .030)], 10, fin, seuil=80).T(repere(p, d, x) @ np.diag([1.35, .85, 1, 1]))


def tirant_porte(c=1):
    """Tirant telescopique de la porte, range le long du panneau quand elle est fermee : tube haut articule sur la porte, tube bas coulissant (diametres 9,0 et 9,8 mm), prolonge par une tige verte en Z
    qui entre dans la bouche du gros tube blanc du bati et ressort par un trou dessous, ou une epingle la verrouille. Rend le tube haut, le tube bas avec son crochet, son epingle et son cable, et la geometrie du mouvement."""
    T = _tirant(c); q, ax, d0, R = T["q"], T["ax"], T["d0"], T["replie"]; M = repere(q, d0, ax); f, a_ = "alu_barre", "acier_usine"; r0, r1, rc = R_HAUT, R_BAS, R_CROCHET; W = lambda x, y, s: np.array([c * x, y, A_S - s])
    # --- tube haut : embout usine a oeil plat, bague, tube
    fut = garde_sens(revolution([(.74, r0), (FUT_TIRANT - .02, r0), (FUT_TIRANT, r0 - .012), (FUT_TIRANT, r0 - .045), (FUT_TIRANT - .4, r0 - .045)], 20, f, seuil=50).T(M))
    fut = fut + revolution([(.36, 0), (.36, .150), (.44, .205), (.48, .215), (.68, .215), (.70, .205), (.76, .205), (.78, r0 + .004), (.78, r0 - .02)], 20, a_, seuil=25).T(M) + revolution([(.96, r0 + .001), (.96, r0 + .012), (.98, r0 + .016), (1.10, r0 + .016), (1.12, r0 + .012), (1.12, r0 + .001)], 20, f, seuil=60).T(M)      # embout, bague sertie
    Mo = repere(q, ax, d0); fut = fut + bloc(enveloppe([(0, 0, .30), (.42, 0, .165)], 20), -.125, .125, .02, a_, .02).T(Mo) + aux(_rivet(.055, .035), [(0, 0)]).T(repere(q + d0 * 1.04, ax) @ tra(0, 0, r0 + .014)) + aux(_rivet(.055, .035), [(0, 0)]).T(repere(q + d0 * 1.04, -ax) @ tra(0, 0, r0 + .014))
    # --- tout le reste est trace porte ouverte, barre accrochee, puis ramene a la position rangee
    u, F, G, E, m = T["u"], T["F"], T["G"], T["E"], T["bouche"]; cote = norme(np.cross(u, (0, 0, 1.0))) * c; cote = cote if cote[0] * c > 0 else -cote; ar = norme(np.cross(cote, u)); ar = ar if ar[2] < 0 else -ar      # cote = vers nous, ar = arriere
    axe = lambda y: F - u * ((y - F[1]) / -u[1]); z1 = R - .655; z0 = z1 - 5.70; bas = F - u * .655                                 # bas : bout du tube, 0,65 in au-dessus du coude
    # tige verte : droite, coude de 0,36 in, longe le fond du gros tube, coude serre au-dessus du trou, bout chanfreine nu
    H = coude([bas - u * .10, F, G, E], [.36, .17], 11); n_ = 16; p = balaye(H, rc, n_, "vert_crochet", bouts=False, lg=5.0); p = garde_sens(p) + revolution([(-.004, rc), (.035, rc - .004), (.075, rc - .045), (.075, 0)], n_, a_, seuil=35).T(repere(E - norme(E - G) * .065, E - G))
    # petit rivet qui tient la tige dans le tube, languette rivetee cote arriere, son bout replie perce, manchon serti du haut
    p = p + _rivet(.060, .040).T(repere(axe(11.13), cote * .96 + ar * -.28) @ tra(0, 0, r1 - .004)) + _rivet(.060, .034).T(repere(axe(11.13), -cote * .96 + ar * .28) @ tra(0, 0, r1 - .004))
    nl = norme(cote * .55 + ar * .84); xl = norme(np.cross(-u, nl)); e = .038; B = axe(11.44) + nl * (r1 - .002); Ml = np.eye(4); Ml[:3, 0], Ml[:3, 1], Ml[:3, 2], Ml[:3, 3] = xl, -u, nl, B; Ml[:3, 0] = np.cross(Ml[:3, 1], Ml[:3, 2]); g = 38.0; hb, ht = .66, .42; k = "champagne"
    arc = lambda r, a0, a1, cy, n=8: [(r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    Mh = Ml @ tra(0, hb, 0) @ rot("X", g); p = p + bloc(arc(.150, 180, 360, .150) + [(.150, hb + e * .34), (-.150, hb + e * .34)], 0, e, .006, k, .006).T(Ml) + bloc([(-.150, -.002), (.150, -.002)] + arc(.150, 0, 180, ht - .150), 0, e, .006, k, .006, trous=[[(.055 * math.cos(t), ht - .165 + .055 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 10, endpoint=False)]]).T(Mh)
    rv = (Ml @ np.array([0, .31, e, 1]))[:3]; p = p + _rivet(.078, .055, 12).T(repere(rv, nl)) + _rivet(.066, .040).T(repere(rv - nl * (2 * r1 + e - .004), -nl))
    trou = (Mh @ np.array([0, ht - .165, e / 2, 1]))[:3]; nh = Mh[:3, 2]
    K1 = W(20.90, 12.34, 65.50); dk = norme(W(21.16, 12.25, 65.90) - K1); zz = norme(np.cross(dk, nh)); p = p + _serti(K1, dk, zz)
    # cable d'acier fin, gaine claire en haut, nu ensuite ; passe devant le gros tube et redescend a l'epingle [V] 865, 873, 874, 877, 854
    C = souple([K1 + dk * .12, W(21.16, 12.25, 65.90), W(21.43, 11.78, 66.42), W(21.60, 11.14, 66.76), W(21.64, 10.55, 66.80), W(21.50, 10.02, 66.56), W(21.24, 9.70, 66.24), W(21.02, 9.55, 66.02)], .22); lc = longueur(C); ig = int(np.argmin(np.abs(C[:, 1] - 11.20) + 9 * (lc < .5)))
    p = p + balaye(allege(C[:ig + 1], 9, .6), .038, 10, "nylon_beige", lg=5.0) + balaye(allege(C[ig - 1:], 9, .6), .021, 8, "inox", lg=5.0)
    boucle = lambda a, b, t, w, n=7: [a + (b - a) * (.5 - .5 * math.cos(math.pi * i / n)) + w * math.sin(math.pi * i / n) for i in range(n + 1)]
    b0 = K1 - dk * .12; p = p + balaye(np.array([b0 + zz * .035, trou + nh * .055 + zz * .05, trou + nh * .060, trou - nh * .035, trou - nh * .055 - zz * .02, trou - nh * .02 - (Mh[:3, 1]) * -.115, b0 - zz * .035]), .019, 6, "inox")      # boucle du cable dans la languette
    # epingle beta : un fil d'acier ; branche droite dans le trou de la tige, oeil devant, branche galbee sous le bout, deux queues a l'arriere
    y = lambda s: float(E[1]) + s; xe = float(E[0]) * c; se = A_S - float(E[2]); Q = lambda dx, dy, ds: W(xe + dx, y(dy), se + ds)
    fil = [Q(-.03, .045, .50), Q(-.015, .085, .34), Q(0, .095, .15), Q(0, .095, 0), Q(.02, .092, -.15), Q(.085, .045, -.33)]; o_ = Q(.20, .015, -.615); ro = .105
    fil += [o_ + np.array([c * .010 * i, ro * math.sin(t), -ro * math.cos(t) * -1]) * [1, 1, 1] for i, t in enumerate(np.radians([-118, -80, -40, 0, 40, 80, 115]))]
    fil += [Q(.235, .070, -.42), Q(.215, -.010, -.24), Q(.165, -.045, -.12), Q(.135, -.055, 0), Q(.150, -.040, .12), Q(.165, -.075, .26), Q(.175, -.150, .40)]
    p = p + balaye(allege(souple(fil, .055), 14, .3), .0235, 8, "inox", lg=5.0)
    # manchon serti du bas, sa boucle dans l'oeil, anneau brise
    K2 = W(20.93, 9.505, 65.90); d2 = norme(W(20.86, 9.43, 65.70) - W(21.02, 9.55, 66.02)); x2 = norme(np.cross(d2, (1, 0, 0))); p = p + _serti(K2, d2, x2, .25)
    b1 = K2 + d2 * .11; w_ = o_ + np.array([0, ro, 0]); p = p + balaye(np.array([b1 + x2 * .03, w_ + np.array([c * .075, .045, .0]), w_ + np.array([c * .03, -.055, .03]), w_ + np.array([-c * .055, -.03, .0]), w_ + np.array([-c * .04, .05, -.03]), b1 - x2 * .03]), .019, 6, "inox")
    ra = .150; oa = o_ + np.array([-c * .02, -.02, ro + ra - .045]); na = norme((.80 * c, .15, .55)); p = p + balaye(np.array([oa + ra * (math.cos(t) * norme(np.cross((0, 1, 0), na)) + math.sin(t) * norme(np.cross(na, np.cross((0, 1, 0), na)))) + na * .030 * (t / (2 * math.pi) - .8) for t in np.linspace(0, 3.4 * math.pi, 31)]), .0145, 6, "acier_usine", lg=5.0)
    p.v = T["range_"](p.v)
    # --- tube bas : levre a la jonction, bouton a ressort et sa fente, bout net autour de la tige verte
    tb = revolution([(z0 + .35, r0 + .002), (z0 + .010, r0 + .002), (z0, r0 + .008), (z0, r1 - .006), (z0 + .012, r1), (z1 - .012, r1), (z1, r1 - .010), (z1, rc + .012), (z1 - .10, rc + .012)], 20, f, seuil=40).T(M)
    w = T["range_"](np.array([F, F + cote * .8 + ar * .6])); k = norme(w[1] - w[0]); k = norme(k - (k @ d0) * d0); M_ = repere(q + d0 * z0, k, d0)                       # [V] bouton a 0,3 in sous la levre, petite entaille sombre (854)
    tb = garde_sens(tb) + bloc(adouci([(-.004, -.034), (.17, -.034), (.17, .034), (-.004, .034)], [0, .03, .03, 0], 45), r1 - .05, r1 + .0025, .0, "interieur_noir").T(M_) + revolution([(r1 - .03, .060), (r1 + .004, .060), (r1 + .030, .046), (r1 + .036, .02), (r1 + .036, 0)], 12, a_, seuil=70).T(M_ @ tra(.34, .0, 0)) + revolution([(r1 - .02, .078), (r1 + .002, .078), (r1 + .002, 0)], 12, "interieur_noir").T(M_ @ tra(.34, .0, 0))
    return fut, tb + p, T


def ferrures_tirant(c=1):
    """Chape du tirant boulonnee a la porte [E], son axe, son ecrou et sa goupille ; agrafe noire a ressort qui retient le tirant replie, et patin beige clair [V] (934)."""
    T = _tirant(c); q, ax, n = T["q"], T["ax"], T["n"]; g, v = "primaire_vert", "visserie"; z = norme(np.cross(n, ax)); H = 1.42 - EP; p = Piece()
    for k in (-1, 1):                                                                                                         # deux oreilles, pied elargi, bossage autour de l'axe
        O_ = [(H - .02, -.62), (H - .02, .62), (H - .16, .60)] + [(.30 * math.cos(a), .30 * math.sin(a)) for a in np.linspace(math.radians(48), math.radians(312), 13)] + [(H - .16, -.60)]
        p = p + bloc(O_, -.040, .040, .014, g, .014).T(repere(q + ax * k * .205, ax, n)) + revolution([(.03, .19), (.062, .19), (.070, .18), (.070, 0)], 18, g, seuil=35).T(repere(q + ax * k * .205, ax * k))
    p = p + bloc(rect(1.90, 1.34, .24), -.03, .055, .015, g).T(repere(q + n * (H - .01), -n, z)) + aux(bombee(.135, v), [(x_, y_) for x_ in (-.72, .72) for y_ in (-.46, .46)], .055).T(repere(q + n * (H - .01), -n, z))
    p = p + tige(-.36, .56, .095, 14, "acier_usine").T(repere(q, ax)) + (revolution([(0, .19), (.03, .19), (.03, .1)], 16, v) + six_pans(.30, .13, fin=v, z0=.03, deux_faces=True)).T(repere(q - ax * .275, -ax)) + (revolution([(0, .19), (.03, .19), (.03, .1)], 16, v) + six_pans(.30, .17, fin=v, z0=.03, deux_faces=True)).T(repere(q + ax * .275, ax))
    p = p + balaye(np.array([q + ax * .51 + z * .19, q + ax * .51 - z * .15, q + ax * .55 - z * .17, q + ax * .565 - z * .10]), .020, 6, "inox")                      # goupille fendue
    # agrafe : deux levres evasees sur une embase vissee
    m = q + T["d0"] * float((pt(S_AGRAFE, abscisse(S_AGRAFE, y=Y_AGRAFE), c, H_AGRAFE) - q) @ T["d0"]); s_ = -3.85 - m[2]; l_ = abscisse(s_, y=float(m[1])); n = normale(s_, l_, c); d = T["d0"]; y = norme(np.cross(n, d)); h = H_AGRAFE - EP; b = "noir_satin"
    K_ = [math.radians(k) for k in range(-138, 139, 23)]; arc = lambda r, x, y_: [(-x, y_)] + [(r * math.sin(k), r * math.cos(k)) for k in K_] + [(x, y_)]; U, W_ = arc(.196, .262, -.29), arc(.246, .305, -.262)      # section : (ecart, hauteur vers la porte), bouts evases
    p = p + bloc(U + W_[::-1], -.24, .24, .012, b, .012).T(repere(m, d, y))
    A = [(-.30, h + .01), (-.30, h - .075), (-.155, h - .15), (-.120, .225), (.120, .225), (.155, h - .15), (.30, h - .075), (.30, h + .01)]; p = p + bloc(A[::-1], -.17, .17, .014, b, .014).T(repere(m, d, y)) + aux(_rivet(.055, .035, 10, v), [(0, 0)]).T(repere(m + n * (h - .078) + y * .235, -n)) + aux(_rivet(.055, .035, 10, v), [(0, 0)]).T(repere(m + n * (h - .078) - y * .235, -n))
    return p + bloc(rect(1.50, .38, .09, pas=30), -.02, .40, .07, "patin_beige").T(_ici(45.0, yd(45.0) + 4.0, c, EP))


