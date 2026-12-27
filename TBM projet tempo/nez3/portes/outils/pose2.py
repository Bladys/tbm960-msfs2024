# -*- coding: utf-8 -*-
"""Deuxieme passe : nervures sans jour, loquets et crochet remesures sur 874/906/934, cadre sans fenetre."""
S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/portes/src/"
f = S + "pieces_capot.py"; t = open(f, encoding="utf-8", newline="").read(); NL = "\r\n" if "\r\n" in t else "\n"; t = t.replace("\r\n", "\n")


def r(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:100]); t = t.replace(a, b)


def entre(d, fin, b):
    """Remplace de d (inclus) a fin (exclu)."""
    global t
    assert t.count(d) == 1, (t.count(d), d[:80]); i = t.index(d); j = t.index(fin, i); t = t[:i] + b + t[j:]


entre("def raidisseurs(c=1):", "NOEUDS_FIXES = [", '''def raidisseurs(c=1):
    """Face interieure d'une porte : trois nervures en omega fermees et leurs semelles tissees, raidisseur le long du bas, feuille de charniere a noeuds, crochet du bas. Releve sur la video (865, 906, 874, 934, 846), camera recalee."""
    from pieces_alentour import loft
    p = Piece(); f = INT; bas = lambda s, k: abscisse(s, y=yd(np.clip(s, 32, 69.4)) + k)
    # nervures : pied avant (station selon l), largeur, longueur curviligne du bout droit, semelles devant et derriere ; pieds a s 36,0 / 51,1 / 66,6 pres de la charniere [V]
    for i, (av, w, l0, w0, w1) in enumerate(((lambda l: float(sl(l, c)) + 3.66, 2.73, 5.15, 1.20, 1.30), (lambda l: float(sl(l, c)) + 18.71, 2.53, 4.90, 1.10, 1.30), (lambda l: float(sarl(l)) - 3.64, 2.42, 4.68, 1.05, 1.10))):
        X = np.linspace(l0 + 1.0, bas(av(20.0) + w / 2, 3.10), 90); N = np.array([normale(av(15.0) + w / 2, x, c) for x in X]); a = np.linalg.norm(np.diff(N, axis=0), axis=1) ** .5; a = np.concatenate([[0], np.cumsum(a + .12 * a.max())])
        L_ = list(np.interp(np.linspace(0, a[-1], 15), a, X)) + ([21.3, 22.4, 24.9, 26.0] if i == 2 else []); L_.sort()                                                       # stations resserrees ou la peau tourne, les memes pour la nervure et sa semelle
        h = lambda l: 1.0 - (.64 * float(np.interp(l, (21.3, 22.4, 24.9, 26.0), (0, 1, 1, 0))) if i == 2 else 0.0)                                                              # la troisieme s'aplatit devant le noeud du bati, a 0,40 in de la peau [E]
        C = [(0, .0), (.25, .44), (.36, .52), (w - .36, .52), (w - .25, .44), (w, .0)]; D = [(-w0, .0), (-w0, .055), (w / 2, .055), (w + w1, .055), (w + w1, .0)]
        p = p + loft([[pt(av(l) + u, l, c, EP + .02 + z * k) for u, z in C] for l, k in [(l0, .0), (l0 + .10, .72), (l0 + .24, 1.0)] + [(l, h(l)) for l in L_]], f, bouts=(True, True))
        p = p + loft([[pt(av(l) + u, l, c, EP - .01 + z) for u, z in D] for l in [max(4.56, l0 - .30), l0 + .24] + L_], "composite_semelle", bouts=(True, True))
    # le long du bas : raidisseur ferme et bourrelet du bord, entre lesquels se logent les loquets ; arete du raidisseur a 2,7 in du bord [V] (934, 874, 906)
    sa, sb = lambda k: sj(yd(33) + k, c) + .95, float(sar(-4.0)) - 1.42
    for k0, k1, d in ((2.68, 3.62, .56), (.52, 1.02, .10)):
        ss = np.linspace(sa(k0), sb, 13); p = p + nappe([[(s, bas(s, k)) for k in (k1, k1 - .10, k0 + .10, k0)] for s in ss], c, EP - .02, lambda i, j, d=d: EP + d * (1.0 if 0 < j < 3 else .55), f)
    return p + feuille_charniere(c) + crochet_bas(c)


''')
entre("PLACES_LOQUETS = {", "def cadre_joints():", '''PLACES_LOQUETS = {1: (35.9, 50.3, 64.7), -1: (38.9, 51.9, 65.0)}                                             # loquet avant, attache, loquet arriere, comme dans loquets()


def crochet_bas(c):
    """Crochet coude a deux vis, pres du bord libre derriere l'attache, gaine rouge sur l'arete du raidisseur et rivets du bord [V] (934, 846) ; a droite, par symetrie [E]."""
    a, m, z = PLACES_LOQUETS[c]; M = _ici(m, yd(m) + 1.15, c, EP); f = "alu_brut"; p = bloc(rect(.92, 1.00, .14, .53, -.06), -.01, .60, .03, "acier_usine").T(M) + aux(ecrou(.20, tige_=.08, fin="cadmium"), [(.35, -.29), (.75, .17)], .78).T(M)
    q = np.array([(.62, -.30), (.42, .62), (-.12, 1.46), (-1.22, 2.02)]); P = coude([(x, y, 0) for x, y in q], .62, 24)[:, :2]; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; n = np.stack([-T[:, 1], T[:, 0]], 1); w = np.linspace(.27, .17, len(P))[:, None]
    g = [tuple(b) for b in P + n * w]; d = [tuple(b) for b in (P - n * w)[::-1]]; b, t = P[-1], T[-1]; bout = [tuple(b + .17 * (math.cos(k) * n[-1] + math.sin(k) * t)) for k in (math.radians(45), math.radians(90), math.radians(135))]
    p = p + bloc(g + bout + d, .60, .78, .03, f).T(M) + balaye(np.array([pt(s, abscisse(s, y=yd(s) + 2.74), c, EP + .54) for s in np.linspace(a + 2.4, a + 5.2, 4)]), .070, 7, "silicone_rouge")
    for s in (a + .1, m - 7.8, m - 4.6, m - 1.2):
        p = p + bombee(.080, "visserie").T(_ici(s, yd(s) + .78, c, EP + .095))
    return p


def ferrure_loquet(c, s, y, sens):
    """Derriere un loquet : corps en acier, platine et ressort, pene plat de 0,9 in rentre (1,2 in en deca du bord), deux ecrous, gousset du coin [V] (874, 906, 934) ; le loquet arriere est la meme piece retournee [E]."""
    M = _ici(s, y + .12, c, EP) @ np.diag([float(sens), 1.0, 1.0, 1.0]); a = "acier_usine"
    p = bloc(rect(2.95, .88, .06, .38, 0), -.02, .52, .03, a) + bloc(adouci([(-1.05, -.40), (1.80, -.40), (1.80, .10), (1.35, .40), (-1.05, .40)], [.05, .05, .05, .16, .05]), .52, .585, .012, "alu_brut") + bloc(rect(.95, .30, .05, .62, .05), .585, .68, .03, a) + aux(bombee(.10, "visserie"), [(-.80, -.24), (-.80, .24), (1.45, -.24)], .583)
    p = p + bloc(adouci([(-1.02, -.44), (-1.02, .40), (-3.15, .40), (-3.15, -.44)], [.04, .04, .26, .26]), .34, .68, .05, a) + aux(ecrou(.20, tige_=.06, fin="cadmium"), [(-3.0, -.62), (2.6, -1.0)], -.02)
    if sens > 0:
        b = s - sj(y, c); p = p + bloc(adouci([(-b + .80, -1.82), (-b + 2.15, -1.72), (-b + .95, -.72)], .06), -.02, .035, .0, "composite_semelle")
    return p.T(M)


''')
r(" + commande_loquets(c)\n", " + crochet_bas(c)\n") if " + commande_loquets(c)\n" in t else None
# cadre : montants d'une piece, sans fenetre
entre("            kb = k1 if dev > 0 else k0; b_ =", "            if dev > 0: p = p + nappe([rang(kb - k, dev) for k in (0, .12)], c, 1.18", '''            kb = k1 if dev > 0 else k0; p = p + nappe([rang(kb - dev * k, dev) for k in (0, .12)], c, EP, *((1.20, f) if dev > 0 else (1.75, "primaire_vert")))
''')
r('c, -.004, .30, "silicone_rouge")', 'c, .022, .30, "silicone_rouge")')
r('b = pt(69.0, abscisse(69.0, x=X_CHARN), c, .10)', 'b = pt(69.0, abscisse(69.0, x=X_CHARN), c, .15)')
r("S_AGRAFE, Y_AGRAFE = 46.3, -2.40 ", "S_AGRAFE, Y_AGRAFE = 46.8, -2.49 ")
entre("    b = m + z * 1.55; s_ = -3.85 - b[2];", "def crochet_tirant(c=1):", '''    return p + bloc(rect(1.50, .36, .06), -.02, .24, .04, "ruban_brun").T(_ici(45.0, yd(45.0) + 4.0, c, EP))


''')
open(f, "w", encoding="utf-8", newline="").write(t.replace("\n", NL)); print("pose 2 faite", NL == "\r\n")
