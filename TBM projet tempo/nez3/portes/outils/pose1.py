# -*- coding: utf-8 -*-
"""Premiere pose des nouvelles fonctions du lot dans src/ (remplacements exacts, une fois)."""
import sys
S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/portes/src/"
def lit(f): return open(S + f, encoding="utf-8", newline="").read()
def ecrit(f, t): open(S + f, "w", encoding="utf-8", newline="").write(t)
def remplace(t, a, b, n=1):
    assert t.count(a) == n, (t.count(a), a[:120]); return t.replace(a, b)
def entre(t, a, b, neuf):
    i = t.index(a); j = t.index(b, i); assert t.count(a) == 1, a[:80]; return t[:i] + neuf + t[j:]

t = lit("pieces_capot.py"); crlf = "\r\n" in t; t = t.replace("\r\n", "\n")
t = remplace(t, "JEU = .028; X_BANDE = 3.35; X_CHARN = 3.365; OUVERTURE_PORTE = 105.0\n",
             "JEU = .028; X_BANDE = 3.35; X_CHARN = 3.55; OUVERTURE_PORTE = 86.0                                          # [V] ouverture calee sur le bord avant et le coin bas de la porte, six images : 86,2 deg, a 1 deg pres\n")

NERV = '''def raidisseurs(c=1):
    """Face interieure d'une porte : trois nervures en omega fermees et leurs semelles tissees, raidisseur le long du bas, feuille de charniere a noeuds, commande des loquets. Releve sur la video (865, 906, 874, 934, 846), camera recalee."""
    from pieces_alentour import loft
    p = Piece(); f = INT; bas = lambda s, k: abscisse(s, y=yd(np.clip(s, 32, 69.4)) + k)
    # nervures : pied avant (station selon l), largeur, longueur curviligne du bout droit, semelles devant et derriere ; pieds a s 36,0 / 51,1 / 66,6 pres de la charniere [V]
    for av, w, l0, w0, w1 in ((lambda l: float(sl(l, c)) + 3.66, 2.73, 5.15, 1.20, 1.30), (lambda l: float(sl(l, c)) + 18.71, 2.53, 4.90, 1.10, 1.30), (lambda l: float(sarl(l)) - 3.64, 2.42, 4.68, 1.05, 1.10)):
        lb = bas(av(20.0) + w / 2, 2.95); L_ = [l0, l0 + .10, l0 + .24] + list(np.linspace(l0 + 1.6, lb, 16)); H = [0.0, .72, 1.0] + [1.0] * 16; C = [(0, .0), (.25, .44), (.36, .52), (w - .36, .52), (w - .25, .44), (w, .0)]
        p = p + loft([[pt(av(l) + u, l, c, EP + .02 + z * h) for u, z in C] for l, h in zip(L_, H)], f, bouts=(True, True))
        L_ = [max(4.56, l0 - .30)] + list(np.linspace(l0 + .9, lb, 17)); D = [(-w0, .0), (-w0, .055), (w / 2, .055), (w + w1, .055), (w + w1, .0)]
        p = p + loft([[pt(av(l) + u, l, c, EP - .01 + z) for u, z in D] for l in L_], "composite_semelle", bouts=(True, True))
    # le long du bas : raidisseur ferme et bourrelet du bord, entre lesquels se logent les loquets
    sa, sb = lambda k: sj(yd(33) + k, c) + .95, float(sar(-4.0)) - 1.42
    for k0, k1, d in ((2.45, 3.35, .56), (.52, 1.02, .10)):
        ss = np.linspace(sa(k0), sb, 13); p = p + nappe([[(s, bas(s, k)) for k in (k1, k1 - .10, k0 + .10, k0)] for s in ss], c, EP - .02, lambda i, j, d=d: EP + d * (1.0 if 0 < j < 3 else .55), f)
    return p + feuille_charniere(c) + commande_loquets(c)


NOEUDS_FIXES = [35.44 + .978 * i for i in range(35)]                                                        # [V] stations des noeuds de la lame fixe, dans les encoches de la feuille de porte ; pas de 0,978 in


def sur_axe(s, c):
    """Point de l'axe de charniere a la station s."""
    a, u = charniere(c); return a + u * ((s - 32.6) / -u[2])


def feuille_charniere(c):
    """Feuille de charniere de la porte, primaire vert : 1,0 in de large, coin avant rond, coin arriere abattu, 35 encoches de 0,48 in, 31 vis au pas de 1,109 in [V]."""
    from pieces_alentour import loft
    v = "primaire_vert"; a, u = charniere(c); z = -normale(50.0, 4.0, c); z = norme(z - (z @ u) * u); x = np.cross(u, z); x = x if x[0] * c > 0 else -x; o = sur_axe(34.8, c); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = u, x, z, o      # x local = arriere, y = vers le bas de la porte, z = vers l'interieur
    L = (68.85 - 34.8) / -u[2]; p = bloc(adouci([(0, .105), (L, .105), (L, .62), (L - .35, .97), (0, .97)], [0, 0, 0, 0, .26]), -.100, .045, .010, v).T(M)
    N = [(0, NOEUDS_FIXES[0] - .24)] + [(a_ + .24, b_ - .24) for a_, b_ in zip(NOEUDS_FIXES, NOEUDS_FIXES[1:])]; A = [math.radians(q) for q in (31, 75, 120, 165, 210, 255, 298, 339)]; S = [(.085 * math.cos(q), .085 * math.sin(q)) for q in A] + [(.13, -.030), (.13, .045)]
    for s0, s1 in N:
        k0, k1 = (0.0 if s0 == 0 else (s0 - 34.8) / -u[2]), (s1 - 34.8) / -u[2]; p = p + loft([[(M @ np.array([k, y_, z_, 1]))[:3] for y_, z_ in S] for k in (k0, k1)], v)
    return p + aux(revolution([(0, .10), (.035, .072), (.045, 0)], 8, "visserie", seuil=70), [((35.10 + 1.109 * i - 34.8) / -u[2], .48) for i in range(31)], .043).T(M)


def _ici(s, y, c, d=0.0):
    """Repere d'une ferrure posee sur le flanc d'une porte fermee : x vers l'arriere, y vers le haut le long de la peau, z vers l'interieur ; origine a d pouces sous la peau."""
    l = abscisse(s, y=y); z = -normale(s, l, c); x = np.array([0, 0, -1.0]); x = norme(x - (x @ z) * z); y_ = np.cross(z, x); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y_ if y_[1] > 0 else -y_, z, pt(s, l, c, d); return M


PLACES_LOQUETS = {1: (35.9, 50.3, 64.7), -1: (38.9, 51.9, 65.0)}                                             # loquet avant, attache, loquet arriere, comme dans loquets()


def commande_loquets(c):
    """Levier coude a deux ecrous derriere l'attache et les deux tringles qui mènent aux loquets, manchon rouge sur celle de l'avant. Avant [V] (846, 934), arriere par symetrie [E]."""
    a, m, z = PLACES_LOQUETS[c]; M = _ici(m, yd(m) + 1.15, c, EP); f = "alu_brut"; p = bloc(rect(.62, 1.35, .14, .0, .0), -.01, .62, .03, "acier_usine").T(M) + aux(ecrou(.20, tige_=.10, fin="cadmium"), [(0, -.38), (0, .40)], .61).T(M)
    q = np.array([(-.05, .05), (-.30, .95), (-.85, 1.72), (-1.95, 2.12)]); P = coude([(x, y, 0) for x, y in q], .55, 24)[:, :2]; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; n = np.stack([-T[:, 1], T[:, 0]], 1); w = np.linspace(.23, .17, len(P))[:, None]
    g = [tuple(b) for b in P + n * w]; d = [tuple(b) for b in (P - n * w)[::-1]]; b, t = P[-1], T[-1]; bout = [tuple(b + .17 * (math.cos(k) * n[-1] + math.sin(k) * t)) for k in (math.radians(45), math.radians(90), math.radians(135))]
    p = p + bloc(g + bout + d, .64, .84, .03, f).T(M) + tige(.58, 1.00, .085, 8, "visserie").T(M @ tra(b[0], b[1], 0))                                       # le bout du levier porte l'axe des tringles
    e = (M @ np.array([b[0], b[1], .92, 1]))[:3]; e2 = (M @ np.array([-.05, .05, .92, 1]))[:3]
    for s, depart, sens in ((a, e, 1), (z, e2, -1)):
        q = (_ici(s, yd(s) + 2.0, c, EP) @ np.array([sens * 1.62, 0, .74, 1]))[:3]; u = norme(q - depart); L = float(np.linalg.norm(q - depart)); p = p + balaye(np.array([depart, q]), .125, 8, f) + revolution([(-.17, 0), (-.17, .155), (.20, .155), (.26, .125)], 8, "acier_usine").T(repere(depart, u))
        if sens > 0:
            p = p + revolution([(L - 3.75, .125), (L - 3.72, .150), (L - .84, .150), (L - .81, .125)], 10, "silicone_rouge").T(repere(depart, u))
    return p


def ferrure_loquet(c, s, y, sens):
    """Derriere un loquet : corps en acier, platine et ressort, pene a bout rond qui passe sous le cadre, deux ecrous [V] (874, 906) ; le loquet arriere est la meme piece retournee [E]."""
    M = _ici(s, y - .10, c, EP) @ np.diag([float(sens), 1.0, 1.0, 1.0]); a = "acier_usine"; bord = (s - sj(y, c)) if sens > 0 else float(sar(y)) - s
    p = bloc(rect(3.15, .84, .06, .28, 0), -.02, .52, .03, a) + bloc(adouci([(-1.25, -.40), (1.80, -.40), (1.80, .10), (1.35, .40), (-1.25, .40)], [.05, .05, .05, .16, .05]), .52, .585, .012, "alu_brut") + bloc(rect(.95, .30, .05, .62, .05), .585, .70, .03, a) + aux(bombee(.10, "visserie"), [(-.95, -.24), (-.95, .24), (1.45, -.24)], .583)
    p = p + bloc(adouci([(-1.32, -.36), (-1.32, .36), (-bord - .42, .36), (-bord - .42, -.36)], [.04, .04, .34, .34]), .56, .95, .05, a, trous=())
    return (p + aux(ecrou(.20, tige_=.06, fin="cadmium"), [(-2.72, -1.08), (2.72, -1.24)], -.02)).T(M)


'''
t = entre(t, "def raidisseurs(c=1):\n", "def cadre_joints():\n", NERV)

# --- cadre et joints
t = remplace(t, '''        def rang(k, dev):
            """Rangee a k pouces du joint avant (dev > 0) ou arriere, vers l'arriere."""
            return [(lambda s: (s, mont(s, q)))(float(sl(mont(32.7, q), c) if dev > 0 else sarl(mont(69.6, q))) + k) for q in F_]
''', '''        def rang(k, dev, F=F_):
            """Rangee a k pouces du joint avant (dev > 0) ou arriere, vers l'arriere."""
            return [(lambda s: (s, mont(s, q)))(float(sl(mont(32.7, q), c) if dev > 0 else sarl(mont(69.6, q))) + k) for q in F]
''')
t = remplace(t, '''            kb = k1 if dev > 0 else k0; G = [rang(kb - dev * k, dev) for k in (0, .12)]; p = p + (nappe(G, c, EP, 1.20, f) + nappe(G, c, 1.18, 3.5, "composite_noir") if dev > 0 else nappe(G, c, EP, 1.75, "primaire_vert"))
''', '''            kb = k1 if dev > 0 else k0; b_ = 32.0 if dev > 0 else 69.4; f0, f1 = [(abscisse(b_, y=yd(b_) + h) - abscisse(b_, x=3.0)) / (abscisse(b_, y=yd(b_) - .6) - abscisse(b_, x=3.0)) for h in (2.52, 1.48)]      # fenetre ou passe le pene du loquet
            for Q, w in ((list(F_[F_ < f0 - .01]) + [f0], 0), ([f0, f1], 1), ([f1] + list(F_[F_ > f1 + .01]), 0)):
                G = [rang(kb - dev * k, dev, Q) for k in (0, .12)]; d1, fin = (1.20, f) if dev > 0 else (1.75, "primaire_vert"); p = p + nappe(G, c, EP, .66 if w else d1, fin) + (nappe(G, c, 1.16, d1, fin) if w and dev < 0 else Piece())
            if dev > 0: p = p + nappe([rang(kb - k, dev) for k in (0, .12)], c, 1.18, 3.5, "composite_noir")
            else: p = p + nappe([rang(k, dev, np.linspace(0, .965, 16)) for k in (-1.20, .12)], c, .62, .68, "primaire_vert")                          # aile qui porte le joint plat du montant arriere [V]
''')
t = remplace(t, '''        # bourrelet rouge continu : montant avant, seuil, montant arriere
''', '''        # bourrelet rouge : montant avant et seuil ; au montant arriere, joint plat de 0,9 in, son bord avant a 1,16 in du joint des panneaux (877, 854 : a = -72,4 a mi-hauteur) [V]
''')
t = remplace(t, '''        D = [ny(se - .08, yd(se) + .16, c, .40)] + [pt(float(sarl(l)) - .08, l, c, .40) for l in np.linspace(abscisse(69.4, y=yd(69.4) + .75), abscisse(69.4, x=3.0), 24)]
        T = coude(A + B + D, .30); r_ = r_ + balaye(T, .285, 12, "silicone_rouge", lg=10.0)
''', '''        from pieces_alentour import loft
        D = np.linspace(abscisse(69.4, y=yd(69.4) - .12), abscisse(69.4, x=3.0), 26); r_ = r_ + loft([[pt(float(sarl(l)) + k, l, c, d) for k, d in ((-1.16, .63), (-1.16, .37), (-1.06, .275), (-.36, .275), (-.26, .37), (-.26, .63))] for l in D], "silicone_rouge", bouts=(True, True))
        T = coude(A + B + [ny(se - .70, yd(se) + .16, c, .40)], .30); r_ = r_ + balaye(T, .285, 12, "silicone_rouge", lg=10.0)
''')

# --- loquet : la boite devient la ferrure relevee
t = remplace(t, '''    return p + _lame(c, s, y, (-1.95, 0, 1.95), lambda a: -.40, lambda a: .40, EP - .02, EP + .62, "alu_brut")          # corps du loquet, derriere la peau
''', '''    return p + ferrure_loquet(c, s, y, sens)          # corps du loquet, derriere la peau
''')

# --- tirant
TIR = '''S_TIRANT, Y_TIRANT, FUT_TIRANT, COURSE_TIRANT = 64.5, -1.10, 20.35, 4.60          # [V] pivot sur la porte : l'axe du tirant, triangule sur six images, y perce la porte ouverte ; longueur du tube haut, course [E] (la bague du tube bas est a 5,7 in de son bout)
S_AGRAFE, Y_AGRAFE = 46.3, -2.40                                                    # [V] 934 : agrafe noire qui retient le tirant replie


def _tirant(c):
    """Geometrie du tirant : axe du pivot, direction rangee, angle, course, et passage du repere « porte ouverte » au repere range. Le pied suit la bouche du tube du noeud du bati (0,36 in devant elle, comme sur la video)."""
    from pieces_alentour import _struts
    l0 = abscisse(S_TIRANT, y=Y_TIRANT); q = pt(S_TIRANT, l0, c, 1.42); o = tourne_porte(q, c, OUVERTURE_PORTE); N = _struts(c)["noeud"]; F = np.array(N[0], float) + np.array([-c * .36, -.20, .36]); L = float(np.linalg.norm(F - o)); replie = L - COURSE_TIRANT
    d0 = norme(pt(S_AGRAFE, abscisse(S_AGRAFE, y=Y_AGRAFE), c, .80) - q)                                                       # direction rangee, vers l'agrafe
    w = tourne_porte(np.array([q, q + (F - o) / L]), c, -OUVERTURE_PORTE); d1 = norme(w[1] - w[0]); ax = norme(np.cross(d0, d1)); ang = math.degrees(math.acos(float(np.clip(d0 @ d1, -1, 1)))); course = COURSE_TIRANT
    def range_(X):
        X = np.atleast_2d(tourne_porte(np.atleast_2d(np.asarray(X, float)), c, -OUVERTURE_PORTE)) - q; a = math.radians(-ang)
        X = X * math.cos(a) + np.cross(ax, X) * math.sin(a) + np.outer(X @ ax, ax) * (1 - math.cos(a)); return X + q - d0 * course
    return dict(q=q, ax=ax, d0=d0, ang=ang, L=L, course=course, F=F, u=(F - o) / L, range_=range_, n=normale(S_TIRANT, l0, c), replie=replie, bouche=np.array(N[0], float), vers=norme(np.array(N[1], float) - np.array(N[0], float)))


def tirant_porte(c=1):
    """Tirant telescopique de la porte, range le long du panneau quand elle est fermee : tube haut articule sur la porte, tube bas coulissant (diametres 9,0 et 9,8 mm).
    Rend le tube haut, le tube bas avec son crochet, son epingle et sa cordelette, et la geometrie du mouvement."""
    T = _tirant(c); q, ax, d0, R = T["q"], T["ax"], T["d0"], T["replie"]; M = repere(q, d0, ax); f = "alu_brut"; r0, r1 = .1775, .1925                 # [V] 0,355 et 0,385 in : 865, 873, 874, 876, 877, 854
    fut = revolution([(.30, 0), (.30, r0), (FUT_TIRANT, r0), (FUT_TIRANT, r0 - .035), (FUT_TIRANT - .3, r0 - .035)], 20, f, seuil=30).T(M)
    fut = fut + revolution([(-.24, 0), (-.24, .30), (.24, .30), (.24, 0)], 18, "acier_usine").T(repere(q, ax)) + tige(-.52, .52, .125, 10, "visserie").T(repere(q, ax)) + revolution([(.20, .150), (.24, .215), (.86, .215), (.92, r0)], 18, "acier_usine").T(M)
    u, F, m, v = T["u"], T["F"], T["bouche"], T["vers"]; cote = norme(np.cross(u, (0, 0, 1.0))) * c; cote = cote if cote[0] * c > 0 else -cote; ar = norme(np.cross(cote, u)); ar = ar if ar[2] < 0 else -ar      # trace porte ouverte : cote = dehors, ar = arriere
    z0, z1 = R - 6.45, R - .78; p = Piece(); E = m + v * 1.30 + np.array([-c * .06, -.12, 0])                                     # crochet coude, entre dans le tube du noeud
    p = p + balaye(coude([F - u * 1.0, F, m + v * .10 + np.array([-c * .16, -.18, 0]), E], [.42, .5]), .125, 12, "primaire_vert")
    vis_ = F - u * 1.02; p = p + revolution([(r1 - .02, .075), (r1 + .03, .070), (r1 + .055, .04), (r1 + .055, 0)], 8, "visserie").T(repere(vis_, norme(cote * .8 + ar * .6)))      # petite vis au bout du tube
    w = F - u * 1.92; lg = bloc(enveloppe([(-.42, 0, .13), (.46, -.02, .105)], 12), -.022, .022, .008, "acier_usine").T(repere(w + ar * (r1 + .085), cote, -u)) + revolution([(.02, .085), (.075, .06), (.085, 0)], 8, "visserie").T(repere(w + ar * (r1 + .07) + u * .30, cote)); p = p + lg      # languette rivetee, cote arriere
    g = m + v * .80 + np.array([-c * .38, -1.20, 0]); a = np.array([0, 0, 1.0]); h = w + ar * (r1 + .09) - u * .46                 # epingle passee dans la tige du dessous ; g : son milieu, h : trou de la languette
    P = souple([h + ar * .06, h + ar * .30 + np.array([c * .05, .03, 0]), h + ar * .75 + np.array([c * .16, -.06, 0]), m + np.array([c * .74, 1.12, -1.20]), m + np.array([c * .92, .42, -1.72]), m + np.array([c * .93, -.30, -1.78]), m + np.array([c * .74, -.98, -1.40]), g + np.array([c * .42, -.10, .10]), g + np.array([c * .10, -.14, .58])], .40)
    p = p + balaye(P, .030, 6, "inox") + manchon(P, .10, .52, .062, "alu_brut", 8, .015) + balaye(np.array([g + a * .66, g - a * .10, g - a * .42 + np.array([0, .02, 0]), g - a * .82 + np.array([c * .10, .06, 0])]), .038, 6, "inox") + balaye(np.array([g + a * .20 + np.array([0, -.075, 0]), g - a * .30 + np.array([0, -.075, 0]), g - a * .74 + np.array([c * .04, -.34, 0])]), .034, 6, "inox")
    p = p + tore(0, .13, .030, 12, 6, "inox").T(repere(g + a * .70 + np.array([0, -.10, 0]), (.8, .2, .5))) + tore(0, .10, .026, 10, 6, "inox").T(repere(g + a * .84 + np.array([0, -.02, 0]), (.2, .9, .3)))
    p.v = T["range_"](p.v); tb = revolution([(z0 + .9, .1785), (z0, .1785), (z0, r1), (z1 - .05, r1), (z1, r1 - .04), (z1, .10)], 20, f, seuil=30).T(M)
    w = T["range_"](np.array([F, F + cote * .8 + ar * .6])); k = norme(w[1] - w[0]); k = norme(k - (k @ d0) * d0)                       # fente en L du verrouillage, tournee vers l'exterieur arriere quand le tirant est deploye
    M_ = repere(q + d0 * z0, k, d0); tb = tb + bloc([(-.01, -.045), (.62, -.045), (.62, -.10), (.76, -.10), (.76, .045), (-.01, .045)], r1 - .05, r1 + .004, .0, "interieur_noir").T(M_) + revolution([(r1 - .03, .05), (r1 + .022, .05), (r1 + .03, .03), (r1 + .03, 0)], 8, "acier_usine").T(M_ @ tra(.66, .0, 0))
    return fut, tb + p, T


def ferrures_tirant(c=1):
    """Chape rivetee a la porte [E] ; agrafe noire a ressort qui retient le tirant replie et son patin brun [V] (934)."""
    T = _tirant(c); q, ax, n = T["q"], T["ax"], T["n"]; p = None
    for k in (-.38, .38):
        x = bloc(enveloppe([(0, 0, .32), (.98, 0, .28)], 14), -.045, .045, .015, "primaire_vert").T(repere(q + ax * k, ax, n)); p = x if p is None else p + x
    z = norme(np.cross(n, ax)); p = p + bloc(rect(1.7, 1.25, .2), -.03, .02, .012, "primaire_vert").T(repere(q + n * 1.24, -n, z)) + aux(bombee(.13, "visserie"), [(x_, y_) for x_ in (-.62, .62) for y_ in (-.42, .42)], .02).T(repere(q + n * 1.24, -n, z))
    m = q + T["d0"] * float((pt(S_AGRAFE, abscisse(S_AGRAFE, y=Y_AGRAFE), c, .80) - q) @ T["d0"]); s_ = -3.85 - m[2]; l_ = abscisse(s_, y=float(m[1])); n = normale(s_, l_, c); z = T["d0"]; y = norme(np.cross(n, z)); h = .80 - EP      # hauteur du tirant au-dessus de la porte
    K_ = [math.radians(k) for k in range(-140, 141, 28)]; arc = lambda r, x, y_: [(-x, y_)] + [(r * math.sin(k), r * math.cos(k)) for k in K_] + [(x, y_)]; U, W_ = arc(.200, .250, -.27), arc(.245, .290, -.24)      # fil plat : (ecart, hauteur vers la porte), bouts evases
    p = p + bloc(U + W_[::-1], -.22, .22, .0, "noir_satin").T(repere(m, z, y)) + bloc(rect(.34, .44, .05), -.02, h - .25, .02, "noir_satin").T(repere(m + n * h, -n, y))
    b = m + z * 1.55; s_ = -3.85 - b[2]; n = normale(s_, abscisse(s_, y=float(b[1])), c); h = float((b - pt(s_, abscisse(s_, y=float(b[1])), c, EP)) @ -n)
    return p + bloc(rect(1.55, .42, .06), -.02, max(.12, h - .22), .04, "ruban_brun").T(repere(b + n * h, -n, z))


def crochet_tirant(c=1):
    """Tige verte sous le tube du noeud, percee pour l'epingle du tirant [V] (865, 874, 877)."""
    T = _tirant(c); m, v = T["bouche"], T["vers"]; q = m + v * .80 + np.array([-c * .38, 0, 0]); return revolution([(-1.47, 0), (-1.47, .115), (-1.44, .145), (-.40, .145)], 14, "primaire_vert", seuil=40).T(repere(q, (0, 1, 0))) + revolution([(-.66, .145), (-.66, .20), (-.60, .22), (-.46, .22)], 14, "peinture_blanche").T(repere(q, (0, 1, 0)))


def charniere(c):
    """Axe de charniere d'une porte : point avant, direction vers l'arriere. Droite la mieux placee sous la peau, a 0,10 a 0,23 in d'elle ; bas de la feuille a la hauteur lue sur la video."""
    a = pt(32.6, abscisse(32.6, x=X_CHARN), c, .20); b = pt(69.0, abscisse(69.0, x=X_CHARN), c, .10); return a, norme(b - a)


'''
t = entre(t, "S_TIRANT, Y_TIRANT, FUT_TIRANT, REPLIE_TIRANT = ", "def tourne_porte(P, c, deg):\n", TIR)
ecrit("pieces_capot.py", t.replace("\n", "\r\n") if crlf else t)

# --- poutre centrale
t = lit("pieces_alentour.py"); crlf = "\r\n" in t; t = t.replace("\r\n", "\n")
LON = '''def longeron():
    """Poutre superieure, primaire vert, sous la bande centrale : lame fixe des deux charnieres et ses noeuds, broche, goupilles filetees au pas de 2,745 in, ame pliee, tole presque horizontale a quatre trous ronds a bord tombe, gousset boulonne. Releve sur la video (865, 906, 874, 873), camera recalee."""
    import pieces_capot as PC
    f = "primaire_vert"; p = Piece(); S0, S1 = 34.60, 69.0; (a, u), (b, _) = PC.charniere(1), PC.charniere(-1); o = (PC.sur_axe(S0, 1) + PC.sur_axe(S0, -1)) / 2; u = np.array([0, u[1], u[2]]); u = norme(u); k = 1 / -u[2]; L = (S1 - S0) * k; h = np.cross(u, (1.0, 0, 0)); h = h if h[1] > 0 else -h
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = (1, 0, 0), h, u, o; H = M @ np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0], [0, 0, 0, 1.0]])      # M : (x, hauteur depuis l'axe, longueur vers l'arriere) ; H : (longueur, x, hauteur)
    trous = [((s - S0) * k, 0.0) for s in (42.8, 50.0, 57.2, 64.4)]; p = p + extrusion([(0, -2.20), (L, -2.20), (L, 2.20), (0, 2.20)], -.72, -.66, [cercle(x, y, 1.45, 28) for x, y in trous], f).T(H)
    p = p + somme([revolution([(-.66, 1.49), (-.655, 1.45), (-.72, 1.41), (-.84, 1.41), (-.84, 1.455), (-.74, 1.455)], 28, f, seuil=50).T(H @ tra(x, y, 0)) for x, y in trous])
    p = p + extrusion([(0, -1.4), (0, 1.4), (-1.75, 1.0), (-1.75, -1.0)], -.72, -.66, fin=f).T(H)                                 # patte de l'avant
    x0 = PC.X_CHARN; A = [math.radians(q) for q in (-50, -10, 35, 80, 125, 170, 215, 238)]; S = [(x0 + .085 * math.cos(q), .085 * math.sin(q)) for q in A] + [(x0 + .005, -.215), (x0 + .070, -.215)]      # noeud : cylindre et sa patte jusqu'a la lame
    for c in (-1, 1):
        W = M @ np.diag([float(c), 1.0, 1.0, 1.0]); G = H @ np.diag([1.0, float(c), 1.0, 1.0])
        p = p + extrusion([(2.53, -.20), (2.53, -.50), (2.495, -.60), (2.43, -.675), (2.34, -.72), (2.18, -.72), (2.18, -.66), (2.325, -.66), (2.39, -.625), (2.44, -.57), (2.47, -.49), (2.47, -.20)], 0, L, fin=f).T(W)      # ame pliee
        p = p + bloc(rect(L, x0 + .07 - 2.36, .0, L / 2, (x0 + .07 + 2.36) / 2), -.25, -.19, .0, f).T(G)                           # lame fixe
        for s in PC.NOEUDS_FIXES:
            z = (s - S0) * k; p = p + loft([[(W @ np.array([x, y, z + e, 1]))[:3] for x, y in S] for e in (-.18, .18)], f)
        P = np.array([(W @ np.array([x0, 0, z, 1]))[:3] for z in (.10, L + .02)] + [(W @ np.array([x0 + .02, .02, L + .14, 1]))[:3], (W @ np.array([x0 + .08, .10, L + .20, 1]))[:3]]); p = p + balaye(P, .042, 6, "acier_usine", lg=40)      # broche, son bout replie a l'arriere
        N = revolution([(.0, .155), (.10, .155), (.125, .12), (.125, .0)], 6, "visserie") + revolution([(.0, .058), (.235, .058), (.25, .04), (.25, 0)], 7, "acier_poli")
        p = p + somme([N.T(W @ tra(2.80, -.25, (s - S0) * k) @ rot("X", 90)) for s in np.arange(35.37, 68.6, 2.745)])
        p = p + aux(revolution([(0, .062), (.030, .046), (.036, 0)], 6, f, seuil=70), [(y, z) for z in np.arange(.9, L - .4, 1.45) for y in (2.27,)], .0).T(W @ np.array([[1, 0, 0, 0], [0, 0, -1, -.72], [0, 1, 0, 0], [0, 0, 0, 1.0]]))
    # gousset a gauche, sous l'ame : bord avant oblique et plie, quatre rivets, un boulon
    q = lambda s, y: ((s - S0) * k, y - .70); C = adouci([q(37.74, 0), q(41.95, 0), q(41.60, -.18), q(40.25, -.66), q(39.55, -.74), q(39.30, -.62)], [0, 0, .2, .25, .2, .1]); Y = np.array([[0, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1.0]])
    p = p + extrusion(C, 2.36, 2.42, fin=f).T(M @ Y) + extrusion([q(37.74, .0), q(37.86, .0), q(39.42, -.62), q(39.30, -.62)], 2.20, 2.42, fin=f).T(M @ Y) + aux(rivet(.075, f), [q(s, -.09) for s in (39.22, 40.12, 40.93, 41.75)], 2.418).T(M @ Y) + ecrou(.19, tige_=.12).T(M @ Y @ tra(*q(39.85, -.47), 2.418))
    return p


'''
t = entre(t, "def longeron():\n", "# ================================================================== bati moteur\n", LON)
ecrit("pieces_alentour.py", t.replace("\n", "\r\n") if crlf else t)

# --- matiere nouvelle, a la toute fin de F, et son motif
t = lit("finitions.py"); crlf = "\r\n" in t; t = t.replace("\r\n", "\n")
i = t.index('    "caoutchouc_noir": '); j = t.index("\n}", i)
t = t[:j] + '\n    "composite_semelle": ((.0640, .0540, .0425), .52, 0, .14, .08, ((.12, .10, .08), .2), .14, "composite tissé, semelle de raidisseur"),' + t[j:]
ecrit("finitions.py", t.replace("\n", "\r\n") if crlf else t)
print("pose faite")
