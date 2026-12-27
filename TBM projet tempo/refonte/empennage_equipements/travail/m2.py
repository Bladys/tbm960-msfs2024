import sys, re
F = sys.argv[1]; b0 = open(F, "rb").read(); s = b0.decode("utf-8").replace("\r\n", "\n")
def r(x, y, k=1):
    global s
    n = s.count(x)
    if n != k: raise SystemExit("ARRET %d/%d : %s" % (n, k, x[:110]))
    s = s.replace(x, y)
def dans(nom, *paires):
    """remplacements limites au corps d'une fonction"""
    global s
    a = s.index("\ndef %s(" % nom) + 1; m = re.search(r"\n(?=\S)", s[a + 5:]); b = a + 5 + (m.start() if m else len(s)); c = s[a:b]
    for x, y, k in paires:
        n = c.count(x)
        if n != k: raise SystemExit("ARRET %s %d/%d : %s" % (nom, n, k, x[:110]))
        c = c.replace(x, y)
    s = s[:a] + c + s[b:]
r('EXT, NOIR = "fuselage_ext", "interieur_noir";', 'EXT, NOIR, FOND = "fuselage_ext", "interieur_noir", "soute_gris";')
r("JEU_NEZ = .25  ", "JEU_NEZ = .17  ")
dans("derive", ("nappe(A[:, 1:-1], NOIR, ref=5", "nappe(A[:, 1:-1], FOND, ref=5", 1), ("bouche(A[0], NOIR)", "bouche(A[0], FOND)", 1), ("creux noir autour", "creux gris (la peau, dans l'ombre) autour", 1))
dans("saumon", ("paire(np.stack([i, f]), NOIR) + echelle(f, f * MIR, NOIR)", "paire(np.stack([i, f]), FOND) + echelle(f, f * MIR, FOND)", 1), ("np.stack([i[0], f[0]]) * MIR]), NOIR)", "np.stack([i[0], f[0]]) * MIR]), FOND)", 1), ("face arrière noire", "face arrière grise", 1))
dans("direction", ("AV[i][1:2] * MIR]), NOIR)", "AV[i][1:2] * MIR]), FOND)", 1), ("AV[i - 1:i + 1, 1] * MIR, NOIR)", "AV[i - 1:i + 1, 1] * MIR, FOND)", 1), ("G[:5] * MIR, NOIR)", "G[:5] * MIR, FOND)", 1), ("G[[4, 5, 0]] * MIR, NOIR)", "G[[4, 5, 0]] * MIR, FOND)", 1), ("echelle(v, v * MIR, NOIR)", "echelle(v, v * MIR, EXT)", 1), ("cl(u)]), NOIR) + bouche(u, NOIR)", "cl(u)]), FOND) + bouche(u, FOND)", 1), ("puis creux noir", "puis creux gris", 1))
dans("plan_fixe", ("np.vstack([f, f[:1]]), NOIR) + bouche(f, NOIR)", "np.vstack([f, f[:1]]), FOND) + bouche(f, FOND)", 1), ("a0 + (a1 - a0) * t], 1), 3.6, 3.4, q=1.0)", "a0 + (a1 - a0) * t], 1), 2.6, 3.4, q=1.0)", 1))
dans("profondeur", ("q = q + nappe(A2, NOIR, ref=4, V=x)", "q = q + nappe(A2, FOND, ref=4, V=x)", 1))
dans("poches", ("NOIR", "FOND", 9 if False else s[s.index("\ndef poches("):s.index("\ndef tab_profondeur(")].count("NOIR")), ("encoche noire", "encoche", 1))
# ferrures : tablettes qui ferment la vue, oeil autour de l'axe, ecrans gris
dans("ferrures", ("bouche(A, NOIR) + bouche(B[::-1], NOIR) + echelle(np.vstack([A, A[:1]]), np.vstack([B, B[:1]]), NOIR)", "bouche(A, FOND) + bouche(B[::-1], FOND) + echelle(np.vstack([A, A[:1]]), np.vstack([B, B[:1]]), FOND)", 1), ("écrans noirs", "écrans gris", 1),
 ('"peinture_blanche", r=.02, n=1) + axe(b, .16) + (boite((4.38, 4.62), (-2.2, 2.28), (-1.2, .70), "plenum_beige", .04) if x < 80 else Piece())).T(M)',
  '"peinture_blanche", r=.03, n=1) + revolution([(-t - .06, 0), (-t - .06, .33 * h / .42), (t + .06, .33 * h / .42), (t + .06, 0)], 16, "peinture_blanche", seuil=50) + axe(b, .16) + tablette(x) + (boite((4.38, 4.62), (-2.2, 2.28), (-1.2, .70), "plenum_beige", .04) if x < 80 else Piece())).T(M)', 1),
 ('axe(h + .08, .21, "acier_sombre")', 'axe(h + .08, .21, "acier_sombre", 12)', 1))
r("def ferrures():\n", '''def tablette(x):
    """tôle peinte de part et d'autre du bras de charnière, à la hauteur de l'axe, du longeron jusque devant l'œil : elle ferme l'encoche du nez de la gouverne, où l'on voyait le jour d'une face à l'autre ; mince et dans le plan de l'axe, elle reste dans l'ouverture à tous les braquages."""
    z0, z1, u1 = (-(45.5 - X_CHM) + .10, X_CHM - 43.4 - .10, 4.40) if x < 80 else (-(89.45 - X_CHE) + .05, X_CHE - 88.90 - .05, 3.55); u0 = .62 if x < 80 else .50; return boite((u0, u1), (-.03, .03), (z0, z1), "peinture_blanche", .015)


def ferrures():
''')
# bras de la charniere du milieu : dessous plus haut, il sort moins du nez
# meches : embase plus mince
dans("perditance", ("[.05, .12, .10, .10, .12], .10), -.04, .055, f, EXT, r=.02, n=1, dos=False)", "[.05, .12, .10, .10, .12], .10), -.04, .022, f, EXT, r=.012, n=1, dos=False)", 1), ("dome(.17, .045, EXT), (np.array([[.14, 0, .055], [1.80, 0, .055]])", "dome(.15, .030, EXT), (np.array([[.14, 0, .022], [1.86, 0, .022]])", 1), ("repere((0, 0, .165), (cs(4.0)", "repere((0, 0, .130), (cs(4.0)", 1))
# boudin de corne fondu
r("def boudin(P, fin=\"degivreur\", h=.06, b=.03, e=.05, retour=0, N=None):", "def boudin(P, fin=\"degivreur\", h=.06, b=.03, e=.05, retour=0, N=None, doux=False):")
dans("boudin", ("H = [P - b * N, P + .5 * h * N, I + h * N]", "H = [P - b * N, P + (.004 if doux else .5 * h) * N, I + h * N]", 1))
dans("boudin_corne", ("return boudin(G, N=unit(n))", "return boudin(G, h=.040, e=.16, N=unit(n), doux=True)      # bords amincis en sifflet : il se fond dans la corne, sans marche", 1))
# vis
dans("vis_direction", (".60, .35) for c in (1, -1)], rondes(flanc_d(y, ligne_tab_dir(y) + .5, -1), .50, .30)), tetes(flanc_d(y0 + r * sn(t), a0 + r * cs(t), -1), \"vis_peinte_8\")", ".52, .30) for c in (1, -1)]), decal(tetes(flanc_d(y, ligne_tab_dir(y) + .5, -1), \"vis_peinte_8\", .30), tetes(flanc_d(y0 + r * sn(t), a0 + r * cs(t), -1), \"vis_peinte_8\", .30))", 1), ("avant du tab à droite (rondelle claire) ; trappe", "; avant du tab et trappe", 1))
dans("vis_arete", (".62, .36)", ".52, .30)", 1))
dans("vis_racine", ('return rondes(Sur(*p).flanc(*VIS_RACINE.T, 1), .48, .28, "vis_inox"), tetes(Sur(tb).flanc(26.92, -360.6, 1), "vis_peinte_8")', 'return tetes(Sur(*p).flanc(*VIS_RACINE.T, 1), "vis_peinte_8", .32), tetes(Sur(tb).flanc(26.92, -360.6, 1), "vis_peinte_8", .30)', 1), ("vis claires du", "vis peintes, à peine marquées, du", 1))
dans("vis_profondeur", ('VIS_CORNE[:, 1]], c), "vis_peinte_8")', 'VIS_CORNE[:, 1]], c), "vis_peinte_8", .30)', 1), ('a0 + r * sn(t), -1), "vis_peinte_8"))', 'a0 + r * sn(t), -1), "vis_peinte_8", .30))', 1))
dans("vis_ventre", ('rondes(sur_coque(np.full(2, np.pi), a), .44, .26, "vis_inox")', 'tetes(sur_coque(np.full(2, np.pi), a), "vis_peinte_8", .30)', 1), ('tetes(Sur(ql).flanc(*VIS_QUILLE.T, 1), "vis_peinte_8")', 'tetes(Sur(ql).flanc(*VIS_QUILLE.T, 1), "vis_peinte_8", .30)', 1), ('tetes(sur_ventre(x, a), "vis_peinte_8")', 'tetes(sur_ventre(x, a), "vis_peinte_8", .30)', 1))
r("decal(vd, va, vn, miroir(vn), vg, vc)", "decal(vd, va, vg)"); r("antennes NAV, détecteur de givre ; vis du dessous du cône", "détecteur de givre")
r("deux(decal(vp, vl, vr),", "deux(decal(vp, vl),"); r("boudin, longeron, congé d'emplanture, cône\"", "boudin, longeron\"")
r("d(decal(hv, ht, miroir(ht), hl, miroir(hl)),", "hr = decal(vr, ht, vn); d(decal(hv, vc, hr, miroir(hr), hl, miroir(hl)),"); r("Vis noyées dans la peinture : porte de visite arrière, tablier,", "Vis noyées dans la peinture : porte de visite arrière, congés d'emplanture, cône, antennes NAV, tablier,")
# antenne NAV : faces des brides maillees serre, vis en relief
r("def cordon(L, A, B, NA, NB, s,", '''def garnit(C, f, fin, pas=1.1, n=None):
    """face courbe de contour C (u, v), maillée avec des points intérieurs au pas voulu : aucune longue diagonale ne sort de la surface f(u, v)."""
    from mathutils.geometry import delaunay_2d_cdt
    C = np.asarray(C, float); lo, hi = C.min(0), C.max(0); G = np.stack(np.meshgrid(*[np.linspace(a, b, max(2, int(np.ceil((b - a) / pas)) + 1))[1:-1] if b - a > pas else np.array([.5 * (a + b)]) for a, b in zip(lo, hi)], indexing="ij"), -1).reshape(-1, 2); d = C - np.roll(C, 1, 0); g = []
    for q in G:
        t = np.clip(((q - C) * -d).sum(1) / np.maximum((d * d).sum(1), 1e-12), 0, 1); l = np.linalg.norm(q - C + t[:, None] * d, axis=1).min(); w = np.roll(C, 1, 0); k = (C[:, 1] > q[1]) != (w[:, 1] > q[1]); x = C[k, 0] + (q[1] - C[k, 1]) / (w[k, 1] - C[k, 1]) * (w[k, 0] - C[k, 0]); g += [q] if l > .12 and (x > q[0]).sum() % 2 else []
    P = np.vstack([C, np.array(g).reshape(-1, 2)]); m = len(C); V, _, T_, *_ = delaunay_2d_cdt([Vector(tuple(p)) for p in P.tolist()], [(i, (i + 1) % m) for i in range(m)], [], 1, 1e-7); V = np.array([tuple(v) for v in V]); X = f(V[:, 0], V[:, 1])
    if n is not None: note(X, n(V[:, 0], V[:, 1]))
    return Piece().ajoute(X, [tuple(t) for t in T_], [[V[i] + _dec_ for i in t] for t in T_ for _dec_ in (0,)] if False else (lambda D: [[V[i] + D for i in t] for t in T_])(dec()), fin)


def cordon(L, A, B, NA, NB, s,''')
r("def plaque(C, w0, w1, f, fin, r=.04, n=2, dos=True, fin_haut=None, appui=0):", "def plaque(C, w0, w1, f, fin, r=.04, n=2, dos=True, fin_haut=None, appui=0, face=None):")
r("return nappe(G, fin) + bouche(G[-1, :-1], fin_haut or fin) + bouche(G[0, :-1], fin)\n\n\ndef garnit", "return nappe(G, fin) + (bouche(G[-1, :-1], fin_haut or fin) if face is None else face(C - A[-1][0] * m)) + bouche(G[0, :-1], fin)\n\n\ndef garnit")
dans("antenne_nav", ("fin, r=.05, n=1, dos=False, appui=.03)", "fin, r=.05, n=1, dos=False, appui=.03, face=lambda C, w=(.33 if k < 0 else .26): garnit(C, lambda u, v: f(u, v, w), fin, 1.1, lambda u, v: nor_derive(v, u)))", 1), ('"vis_inox", .32)', '"vis_peinte_8", .27)', 1))
# feu
a = s.index('    M = repere(tuple(C_FEU), tuple(N_FEU), (0, 1, 0)); q = revolution('); b = s.index("# ================================================================== petites pièces : outils")
s = s[:a] + '''    M = repere(tuple(C_FEU), tuple(N_FEU), (0, 1, 0)); q = revolution([(-.40, .985), (.095, .985), (.140, .962), (.156, .915), (.153, .850), (.125, .800), (-.03, .790)], 56, "alu_brosse", seuil=70) + revolution([(-.03, .790), (.04, .70), (.04, .665)], 40, "phare_fond", seuil=20) + revolution([(.04, .665), (.085, .66), (.095, .65), (.095, 0)], 40, "phare_platine", seuil=30)      # bague, fond sombre, carte ronde

    def bloc(x, y, lx, ly, z, fin, zb=.08, c=0.0):
        """boîtier sans dessous, x vers le haut, y en travers."""
        s = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1)]) * .5; R = np.stack([np.c_[x + (lx - 2 * d) * s[:, 0], y + (ly - 2 * d) * s[:, 1], np.full(5, w)] for d, w in (((0, zb), (0, z - c), (c, z)) if c else ((0, zb), (0, z)))]); return nappe(R, fin) + nappe(np.stack([R[-1][[0, 1]], R[-1][[3, 2]]]), fin)
    puce = lambda x, y, l, z: nappe(np.array([[(x - l / 2, y - l / 2, z), (x - l / 2, y + l / 2, z)], [(x + l / 2, y - l / 2, z), (x + l / 2, y + l / 2, z)]]), "diode_blanche"); cuve = lambda x, y, r, z: revolution([(z, r), (z + .035, r + .022), (z + .035, r + .034), (z - .02, r + .034)], 12, "phare_optique", seuil=40).T(tra(x, y, 0))      # puce tournée vers l'arrière par construction ; son petit réflecteur rond
    e = Piece()
    for i in (-1, 1):                                                              # feu de position : quatre diodes au centre (y entre 19,76 et 20,24 : l'export les reconnaît ainsi) ; de chaque côté, un petit bloc noir et la platine de la glace
        for j in (-1, 1): q = q + cuve(i * .070, j * .070, .036, .10); e = e + puce(i * .070, j * .070, .046, .108)
        q = q + bloc(0, i * .330, .20, .15, .155, "noir_brillant", c=.02) + bloc(0, i * .870, .105, .075, .162, "noir_satin", .08)
    for x, n in ((.440, 6), (-.500, 5)):                                           # éclats : une rangée de diodes au phosphore jaune sous sa réglette réfléchissante, en haut et en bas
        l = .102 * n; q = q + bloc(x, 0, .105, l + .02, .135, "phare_diode", c=.012) + bloc(x + math.copysign(.085, x), 0, .030, l + .03, .20, "phare_optique", c=.01)
        for k in range(n): e = e + puce(x, (k - (n - 1) / 2) * .102, .058, .140)
    g = revolution([(1.02, 0)] + [(.20 + .82 * sn(a), .775 * cs(a)) for a in (78, 66, 54, 42, 30, 18, 8, 0)] + [(.02, .775)], 40, "verre_feu", seuil=80); return q.T(M), g.T(M), decal(e.T(M))


''' + s[b:]
r("diodes en « I » (deux rangées de part et d'autre d'un bloc central) au phosphore jaune, deux blocs noirs,", "carte ronde en retrait : quatre petites diodes au centre, chacune dans son réflecteur, une rangée au phosphore jaune en haut et en bas,")
# guignol
r("R = [section_car(t) for t in (4.5, 4.44, 4.28, 4.0, 3.55, 2.9, 2.0, .9, 0)]", "R = [section_car(t) for t in (4.5, 4.475, 4.43, 4.36, 4.26, 4.12, 3.92, 3.66, 3.32, 2.9, 2.4, 1.8, .95, 0)]")
r("for u in (.33, .67)] + [g, P2]", "for u in (.2, .4, .6, .8)] + [g, P2]"); r("rentrée de e : 11 points", "rentrée de e : 15 points")
dans("guignol", ("nappe(np.array(R), EXT, ref=5)", "nappe(np.array(R), EXT, ref=7)", 1), ("nappe(np.array(I), NOIR, ref=5)", "nappe(np.array(I), NOIR, ref=7)", 1), ("o(V[0], (150, 105, 62, 22))", "o(V[0], np.linspace(150, 22, 9))", 1), ("o(V[2], (72, 36, 0, -36, -72))", "o(V[2], np.linspace(72, -72, 11))", 1), ("t = np.array([2.1, 2.7, 3.3, 3.85, 4.25, 4.6])", "t = np.array([2.1, 2.4, 2.7, 3.0, 3.3, 3.6, 3.85, 4.07, 4.25, 4.43, 4.6])", 1),
 ('''    b = revolution([(-.01, .215), (.03, .215), (.04, .18), (.14, .175), (.17, .13), (.11, 0)], 8, "acier_phosphate", seuil=50); x, t = np.array(V).T; P = f(x, t, .05); q = q + repete(b, (P, unit(f(x, t, .3) - P)))
''', "", 1), ("sa bride à trois oreilles et trois vis noires [M] et la vis", "sa bride à trois oreilles (vis : vis_guignol) [M] et la vis", 1))
r("def biellettes_prof():", '''def vis_guignol():
    """trois vis à tête plate de la bride, noyées dans la peinture : relief seul."""
    x, t = np.array([(44.33, 1.32), (40.03, 1.32), (42.17, 5.27)]).T; f = lambda d: sur_plan(x, ligne_tab_prof(x) + t, -1, d); P = f(.05); s, _PEAU[0] = _PEAU[0], None
    try: return tetes((P, unit(f(.3) - P)), "vis_peinte_8", .36)
    finally: _PEAU[0] = s


def biellettes_prof():''')
r("    return decal(*q)\n\n\ndef vis_arete", "    return decal(*q, vis_guignol())\n\n\ndef vis_arete")
# trappes rondes
r("cercle(y0, a0, r0, 36)", "cercle(y0, a0, r0, 60)"); r("cercle(x0, a0, r0, 36)", "cercle(x0, a0, r0, 60)"); r("cercle(*GIVRE, 3.48, 40)", "cercle(*GIVRE, 3.48, 64)")
# quilles
r("+ .035, y[j]), (float(aj(yb)) + .035, yb)", "+ .001, y[j]), (float(aj(yb)) + .001, yb)"); r("C2 = [(float(aj(y[j])) - .035, y[j])]", "C2 = [(float(aj(y[j])) - .001, y[j])]"); r("(float(aj(yb)) - .035, yb)]", "(float(aj(yb)) - .001, yb)]")
r("for a0, a1 in ((-273.95, -313.25), (-314.35, -325.2), (-325.8, -330.9)):", "for a0, a1 in ((-273.95, -313.797), (-313.803, -325.497), (-325.503, -330.9)):"); r("for a0, a1 in ((-273.95, -313.74), (-313.84, -330.9)):", "for a0, a1 in ((-273.95, -313.787), (-313.793, -330.9)):")
r("P = au_dela(a, .92)", "P = au_dela(a, 1.02)"); r("y = np.linspace(26.45, 26.92, 3); x = np.linspace(.86, -.86, 3)", "y = np.linspace(26.62, 26.92, 3); x = np.linspace(.86, -.86, 3)")
open(F, "wb").write(s.replace("\n", "\r\n").encode("utf-8")); compile(s, F, "exec"); print("ok")
