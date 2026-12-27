# -*- coding: utf-8 -*-
"""premiere passe sur pieces_fus_coffre.py : planche T, coques ouvertes, contours fins, moquette repetee, sangles tissees, decalcomanies."""
import sys, re
F, ESC = sys.argv[1:3]; t = open(F, encoding="utf-8").read(); e = open(ESC, encoding="utf-8").read()


def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:120]); t = t.replace(a, b)


def prend(nom):
    i = e.index("def %s(" % nom); j = e.index("\n\n\n", i); return e[i:j]


rem("import dessins_fus_coffre as DE\n", "import dessins_fus_coffre as DE\nimport rubans as RB\n")
rem("""def d_(p, nom, os_, libelle, ref, eclate=(0, 0, 0), **k): return dict(p=p, nom=nom, os_=os_, libelle=libelle, ref=ref, eclate=eclate, **{"atlas": "D", **k})
""", '''def d_(p, nom, os_, libelle, ref, eclate=(0, 0, 0), **k):
    """entree de pieces() : planche T par defaut ; D ne garde que la tole peinte par la livree ; M, moquette repetee ; R et U, bandes et decalcomanies."""
    d = dict(p=p, nom=nom, os_=os_, libelle=libelle, ref=ref, eclate=eclate, **{"atlas": "T", **k})
    if not hasattr(p, "data"):
        if d["atlas"] in "TD": recarte(p)
        elif d["atlas"] in "RUM": p.sens = True
    if d["atlas"] == "U": d.setdefault("niv", 2)
    return d


''' + prend("recarte") + "\n\n\n" + prend("tetes") + '''


def oriente(p):
    """met les faces de chaque volume ferme vers le dehors (signe du volume), corps par corps."""
    v = np.asarray(p.v, float); ids = np.unique(np.round(v * 1e4 + .137).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); pere = np.arange(ids.max() + 1)
    def racine(i):
        while pere[i] != i: pere[i] = pere[pere[i]]; i = pere[i]
        return i
    for f in p.f:
        a = racine(ids[f[0]])
        for i in f[1:]: pere[racine(ids[i])] = a
    V = {}; c = v.mean(0); R = [racine(ids[f[0]]) for f in p.f]
    for f, r in zip(p.f, R): q = v[list(f)] - c; V[r] = V.get(r, 0.0) + float(np.einsum("ij,ij->", np.broadcast_to(q[0], q[1:-1].shape), np.cross(q[1:-1], q[2:])))
    for i, r in enumerate(R):
        if V[r] < 0: p.f[i] = tuple(p.f[i])[::-1]; p.uv[i] = list(p.uv[i])[::-1]
    return p


def ouvre(p, cache=("cuivre",), vers=None):
    """coque ouverte : d'un solide ferme, retire les faces jamais vues, marquees par leur finition ou tournees vers le mur (vers = direction du mur) ; le sens des faces est fixe avant."""
    oriente(p); v = np.asarray(p.v, float); k = []
    for i, f in enumerate(p.f):
        if p.m[i] in cache: continue
        if vers is not None:
            q = v[list(f)]; n = np.cross(q[1:-1] - q[0], q[2:] - q[0]).sum(0)
            if n @ np.asarray(vers, float) > .97 * np.linalg.norm(n): continue
        k.append(i)
    q = Piece(); q.v = p.v; q.f, q.uv, q.m = [p.f[i] for i in k], [p.uv[i] for i in k], [p.m[i] for i in k]; q = B.propre(q); q.sens = True; return q
''')
rem("""    D = T.serre(C, .2, .2); d = np.roll(D, -1, 0) - D;""", """    D = T.serre(C, .1, .2); d = np.roll(D, -1, 0) - D;""")
rem("""a += abs(t[i] - t[i - 1]); l += float(np.linalg.norm(D[i] - D[i - 1]))
""", """a += abs(t[i] - t[i - 1]); l += math.hypot(D[i, 0] - D[i - 1, 0], .3 * (D[i, 1] - D[i - 1, 1]))      # la peau est courbe en travers, presque droite en long
""")
# ------------------------------------------------ cadre
rem("""_q = [math.radians(a) for a in (18, 36, 54, 72, 90)]
COTE_E = [.85, .15, .04, .032, -.012, -.03, -.05] + [-.03 - .485 * math.sin(a) for a in _q] + [-.515, -.515, -.515, -.50, -.445, -.445, -.445, -.10, .85]
COTE_D = [-.085, -.085, -.085, -.115, -.115, -.085, -.0855] + [-.085 - .555 * (1 - math.cos(a)) for a in _q] + [-.71, -.93, -.97, -1.0, -1.0, -.93, -.71, -.19, -.122]
""", """PAS_C = 5.4                                                                       # un point par sommet du contour : les coins sont ronds (avant : un sur deux, 15 degres par facette)
_q = [math.radians(a) for a in (22.5, 45, 67.5, 90)]
COTE_E = [.05, .032, -.012, -.05] + [-.03 - .485 * math.sin(a) for a in _q] + [-.515, -.502, -.475, -.445, -.445, -.445]
COTE_D = [-.085, -.115, -.115, -.0855] + [-.085 - .555 * (1 - math.cos(a)) for a in _q] + [-.93, -.978, -1.0, -1.0, -.93, -.64]      # cote 7 (-.64 a -.93) : face droite de la levre, percee par les penes ; dos ferme par la derniere cote, jamais vu
""")
rem("""C = contour_gaches(7.6, 2.2); W = T._dehors(C, True); E, D = (np.tile(np.array(q), (len(C), 1)) for q in (COTE_E, COTE_D)); fins = ["cadre_porte_gris"] + ["joint_noir"] * 5 + ["cadre_porte_gris"] * 10 + ["primaire_vert"] * 5      # noir au fond du joint de la porte seulement ; gris sous le trait fin de la charniere et sur la levre
    p = anneau(sections(C, W, E, D), fins, True, [(i0, i1, 12, 17) for i0, i1 in rangs_gaches(C)]);""", """C = contour_gaches(PAS_C, 2.2); W = T._dehors(C, True); E, D = (np.tile(np.array(q), (len(C), 1)) for q in (COTE_E, COTE_D)); fins = ["joint_noir"] * 3 + ["cadre_porte_gris"] * 9 + ["primaire_vert"] + ["cuivre"]      # noir au fond du joint de la porte seulement ; gris sous le trait fin de la charniere et sur la levre
    p = ouvre(anneau(sections(C, W, E, D), fins, True, [(i0, i1, 7, 12) for i0, i1 in rangs_gaches(C)]));""")
rem("""P = KS.point(Q + en * X, dn); p = Piece()
    for a, b in zip(P, P[1:]):""", """P = KS.point(Q + en * X, dn); cad = oriente(cad); p = Piece()
    for a, b in zip(P, P[1:]):""") if False else None
rem("""16, "plastique_noir", seuil=40); L.insert(0, d_(cad + p.T(M), "SOUTE_CADRE",""", """16, "plastique_noir", seuil=40); cad = cad + oriente(p.T(M)); cad.sens = True; L.insert(0, d_(cad, "SOUTE_CADRE",""")
rem("""    p += bandeau(b); cad = p
""", """    cad = p + oriente(bandeau(b))
""")
rem("""    cad += bloc(rect(3.85, 1.52, .55, pas=18), -.03, .07, .03, "plastique_blanc").T(M);""", """    cad += oriente(bloc(rect(3.85, 1.52, .55, pas=18), -.03, .07, .03, "plastique_blanc").T(M));""")
rem("""cad += extrusion(rect(.42, .17), -.05, .035, fin="caoutchouc_noir").T(repere((22.9, y1 + t * (7.305 + .0124 * (af + 79.4) - y1), af), n, (0, 0, -1)))""", """cad += oriente(extrusion(rect(.42, .17), -.05, .035, fin="caoutchouc_noir").T(repere((22.9, y1 + t * (7.305 + .0124 * (af + 79.4) - y1), af), n, (0, 0, -1))))""")
rem(""""[M] place, longueur et largeur : F-HAHF, N330KT ; pas des nœuds, un demi-pouce : LVYd", (4, 3, 0)))""", """"[M] place, longueur et largeur : F-HAHF, N330KT ; pas des nœuds, un demi-pouce : LVYd", (4, 3, 0), atlas="D"))""")
# ------------------------------------------------ porte
rem("""JOINT = [(-.09, -.046), (-.09, -.064), (-.20, -.100), (-.30, -.158), (-.40, -.262), (-.46, -.362), (-.545, -.46), (-.645, -.495), (-.745, -.455), (-.81, -.36), (-.81, -.046)]
CAISSON = [(-.80, -.045), (-.80, -.71), (-.80, -.93), (-.80, -1.0), (-.83, -1.035), (-.935, -1.035), (-.935, -.985), (-.85, -.985), (-.85, -.93), (-.85, -.71), (-.85, -.045)]
""", """JOINT = [(-.09, -.064), (-.47, -.084)] + [(-.625 + .19 * math.cos(math.radians(a)), -.27 + .19 * math.sin(math.radians(a))) for a in (52, 18, -14, -46, -80, -116, -152)] + [(-.815, -.20)]      # boudin tubulaire sur sa semelle : il suit la levre du cadre porte fermee [V] LVYd, TBM 900
CAISSON = [(-.80, -.25), (-.80, -.71), (-.80, -.93), (-.80, -1.0), (-.83, -1.035), (-.935, -1.035), (-.935, -.985), (-.85, -.93), (-.85, -.71)]
""")
rem(""""[M] contour ; [R]", (14, 0, 0)))
    C = echantillon(CS, 11.0, 2.4); L.append(d_(T.moulure(KS, C, JOINT, "garniture_grise", bord=(9, 9)), "SOUTE_PORTE_JOINT",""", """"[M] contour ; [R]", (14, 0, 0), atlas="D"))
    C = echantillon(CS, PAS_C, 2.2); W = T._dehors(C, True); E, D = (np.broadcast_to(np.array([q[i] for q in JOINT]), (len(C), len(JOINT))) for i in (0, 1)); L.append(d_(ouvre(anneau(sections(C, W, E, D), ["gris_boitier"] * (len(JOINT) - 1) + ["cuivre"])), "SOUTE_PORTE_JOINT",""")
rem("""    C = contour_gaches(11.0, 2.4); W = T._dehors(C, True); E, D = (np.broadcast_to(np.array([q[i] for q in CAISSON]), (len(C), len(CAISSON))) for i in (0, 1)); cais = anneau(sections(C, W, E, D), "cadre_porte_gris", True, [(i0, i1, 1, 8) for i0, i1 in rangs_gaches(C)])""", """    C = contour_gaches(PAS_C, 2.2); W = T._dehors(C, True); E, D = (np.broadcast_to(np.array([q[i] for q in CAISSON]), (len(C), len(CAISSON))) for i in (0, 1)); cais = ouvre(anneau(sections(C, W, E, D), ["cadre_porte_gris"] * 6 + ["cuivre"] * 3, True, [(i0, i1, 1, 7) for i0, i1 in rangs_gaches(C)]))""")
rem("""T.decale(echantillon(CS, 11.0, 2.4), -.95), fentes()""", """T.decale(echantillon(CS, PAS_C, 2.4), -.95), fentes()""")
rem("""densite=.6))
    Q, X = TC.ligne(9,""", """densite=.6, detail="MOQUETTE"))
    Q, X = TC.ligne(9,""")
rem("""    L.append(d_(cais + lame(Q, X) + somme([corps.T(R) for R, _ in PENES]), "SOUTE_PORTE_CAISSON",""", """    cais = cais + oriente(lame(Q, X)) + oriente(somme([corps.T(R) for R, _ in PENES])); cais.sens = True
    L.append(d_(cais, "SOUTE_PORTE_CAISSON",""")
rem("""1200, "alu_brut", R, .028,""", """880, "alu_brut", R, .028,""")
# ------------------------------------------------ parois : moquette repetee, une seule face
i = t.index("def parois():"); j = t.index("# ================================================================== 6. tablette", i)
t = t[:i] + '''def moquette(p, angle=60.0):
    """garniture de moquette repetee : la face vue seulement, cartes en pouces (planche M)."""
    p = ouvre(p); p.m = ["moquette"] * len(p.f); p.angle = angle; return p


def parois():
    """Garnitures du coffre : feutre chine en matiere repetee, a maille assez serree pour porter l'ombre des coins ; le dos, contre la structure, n'est pas modelise."""
    L = []; g = lambda x: np.asarray(x, float); dos = ("cuivre", "cuivre")
    # paroi avant
    bas = [(x - .06 * (x > 7.2), y - .08) for x, y in BOSSE]; bas = bas + [(-x, y) for x, y in bas[::-1]]; yl = np.array([Y_SOL - .08, -11.5, -9, -6.5, -4, -1.5, 1, 3.5, 6, 8.0]); xl = x_peau(yl, A_AV, -1.1)
    C = np.array([(-20.08, 8.0), (-20.08, Y_SOL - .08)] + bas[::-1] + list(zip(xl, yl))); P, tr, _, _ = T.triangule(C, [], (2.7, 2.7)); p = Piece().ajoute(np.c_[P, np.full(len(P), A_AV)], [tuple(int(i) for i in q)[::-1] for q in tr], [[tuple(P[int(i)]) for i in q[::-1]] for q in tr], "moquette"); p.angle = 60.0
    L.append(d_(p, "SOUTE_PAROI_AVANT", FU, "Paroi avant du coffre, garnie de feutre gris, contre la cloison pare-feu", "[V] LVY1 garniture ; [O] place", (0, 0, 5), atlas="M", ouvert=1))
    yh = np.array([7.95, 9, 10, 11, 12, 13, Y_PLAFOND + .05]); xh = x_peau(yh, A_AV, -1.1); yd = np.array([Y_PLAFOND + .05, 13.2, 12.8, 12.3, 11.6]); p = ouvre(extrusion(list(zip(x_droit(yd, F.A_PAREFEU - .11, maxi=20.08), yd)) + [(-20.08, 7.95)] + list(zip(xh, yh)), A_AV + .03, F.A_PAREFEU - .11, fin="interieur_noir"), vers=(0, 0, 1))
    L.append(d_(p, "SOUTE_PAROI_AVANT_HAUT", FU, "Haut de la cloison avant, peint en noir au-dessus de la tablette", "[E]", (0, 0, 5), densite=.35, ouvert=1))
    # paroi arriere : part du retour du cadre et s'evase jusqu'a son plan
    t = g([0, .07, .18, .30, .42, .55, .66, .77, .88, 1]); col = [(-.97, .48), (-1.35, .37), (-2.0, .22), (-3.0, .145)]; xs = [15.6, 12.7, 9.75, 8.98, 8.20, 7.10, 4.3, 1.4, -1.4, -4.3, -7.10, -8.20, -8.98, -9.75, -12.4, -15.0, -17.6, -20.08]; A = np.zeros((len(t), len(col) + len(xs), 3))
    for j, (d, e) in enumerate(col): y = Y_SOL - .08 + t * (Y_PLAFOND + .05 - Y_SOL + .08); x = np.concatenate([x_peau(y[k:k + 1], a_arriere(y[k]), d) for k in range(len(y))]); A[:, j] = np.stack([x, y, a_arriere(y) - .145 + e], 1)
    for j, x in enumerate(xs): b = float(y_sol(x)) - .08; y = b + t * (Y_PLAFOND + .05 - b); A[:, len(col) + j] = np.stack([np.full(len(t), x), y, a_arriere(y)], 1)
    L.append(d_(moquette(nappe(A, A - [0, 0, .09], "moquette", *dos)), "SOUTE_PAROI_ARRIERE", FU, "Paroi arrière du coffre, garnie de feutre gris, évasée derrière la lèvre du cadre", "[V] LVYd, LVY1", (0, 0, -5), atlas="M", ouvert=1))
    # plancher : bas de chaque cote, bosse carenee sur le caisson du train
    x0 = float(x_peau(np.array([Y_SOL]), -84.0, -1.06)[0]); pr = [(x0, Y_SOL), (18.6, Y_SOL), (15.6, Y_SOL), (12.6, Y_SOL)] + BOSSE + [(3.6, Y_BOSSE), (0, Y_BOSSE), (-3.6, Y_BOSSE)] + [(-x, y) for x, y in BOSSE[::-1]] + [(-12.6, Y_SOL), (-16.2, Y_SOL), (X_DROITE - .08, Y_SOL)]; q = g(pr); d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); n = np.stack([d[:, 1], -d[:, 0]], 1); n = n * np.where(n[:, 1:] < 0, -1, 1); r = q - .12 * n
    M = lambda c: np.stack([np.c_[c, A_AV + .05 + f * (a_arriere(c[:, 1]) - .05 - A_AV - .05)] for f in (0, .08, .24, .42, .60, .78, .92, 1)], 1); L.append(d_(moquette(nappe(M(q), M(r), "moquette", *dos)), "SOUTE_PLANCHER", FU, "Plancher du coffre, avec la bosse centrale qui coiffe le caisson du train avant", "[M] LVY1 hauteurs ; [E] flancs de la bosse", (0, -6, 0), atlas="M", ouvert=1))
    # bordure : bande tissee cousue sur la tranche du feutre, tout le long de l'ouverture
    s = [(0, .0), (.02, .055), (.15, .075), (.28, .055), (.30, 0)]; s = [(x - .15, h) for x, h in s]; k = [i for i in range(len(t)) if A[i, 0, 1] < 7.3]; ar = np.array([A[i, 0] + .5 * RB._n(A[i, 1] - A[i, 0]) * .30 for i in k]); av = np.stack([xl[1:-1] - .16, yl[1:-1], np.full(len(yl) - 2, A_AV)], 1); so = np.array([(x0 - .16, Y_SOL, A_AV + .1 + f * (float(a_arriere(Y_SOL)) - A_AV - .3)) for f in (0, .5, 1)])
    p = RB.ruban(ar, (.25, 0, 1.0), "bord_moquette", section=s) + RB.ruban(av, (0, 0, -1.0), "bord_moquette", section=s) + RB.ruban(so, (0, 1.0, 0), "bord_moquette", section=s)
    L.append(d_(p, "SOUTE_MOQUETTE_BORD", FU, "Bordure tissée du feutre, le long de l'ouverture du coffre", "[V] LVY1 ; [E] largeur", (3, 0, 0), atlas="R", ouvert=1))
    # paroi droite et plafond sombre
    y = np.array([Y_SOL - .08, -10.5, -7.5, -4.5, -1.5, 1.5, 4.5, 7.2, 9.5, 11.2, 11.9, 12.5, 13.0, 13.3, Y_PLAFOND + .05]); f = np.array([0, .12, .26, .45, .62, .82, 1]); A = np.stack([A_AV + .05 + f * (float(a_arriere(v)) - .06 - A_AV - .05) for v in y], 1)      # paroi droite : plane, puis inclinee en haut le long de la peau
    X = lambda d, m: np.stack([x_droit(y, A[i, -1], d, m) for i in range(len(f))]); G0, G1 = (np.stack([x, np.broadcast_to(y, x.shape), A], 2) for x in (X(-RETRAIT_D - .09, -X_DROITE), X(-RETRAIT_D, -X_DROITE + .09))); L.append(d_(moquette(nappe(G0, G1, "moquette", *dos)), "SOUTE_FOND", FU, "Paroi droite du coffre, garnie de feutre, derrière le panneau vissé du flanc droit", "[E] place", (-5, 4, 0), atlas="M", ouvert=1))
    x0, x1 = (float(x_peau(np.array([Y_PLAFOND]), a, -.9)[0]) for a in (-76, -92)); ar = .06 - float(a_arriere(Y_PLAFOND)); ad = [-75.9, -77.0, -78.0, -79.0, -80.0, -81.5, -84.0]; p = extrusion([(x0, 75.9), (x1, ar), (-20.08, ar)] + [(float(x_droit(Y_PLAFOND + .09, a, maxi=20.08)[0]), -a) for a in ad[::-1]], 0, .09, fin="interieur_noir").T(np.array([[1.0, 0, 0, 0], [0, 0, 1, Y_PLAFOND], [0, -1, 0, 0], [0, 0, 0, 1]])); L.append(d_(ouvre(p, vers=(0, 1, 0)), "SOUTE_PLAFOND", FU, "Plafond sombre du coffre, au-dessus du coffret électrique", "[E]", (0, 6, 0), densite=.35, ouvert=1)); return L


''' + t[j:]
# ------------------------------------------------ tablette : trous en decalcomanie
rem("""V = [adouci(v, .38, 45) for v in VIDES]; T_ = V + [q for z in PERFORE for q in perforations(z)]; C =""", """V = [adouci(v, .38, 22.5) for v in VIDES]; T_ = V; C =""")
rem("""    p = b((x0 - .05, x0 + .02),""", """    p = Piece(); p += b((x0 - .05, x0 + .02),""")
# ------------------------------------------------ sangles
i = t.index("    p = Piece()\n    for a, ph in ((-79.6, .4), (-88.4, 2.1)):"); j = t.index("    L.append(d_(ann + p, \"SOUTE_ARRIMAGE\"", i); k = t.index("\n", j)
t = t[:i] + '''    p = Piece(); s = Piece(); lg = [(-.5, 0), (-.488, .05), (.488, .05), (.5, 0)]
    for a, ph in ((-79.6, .4), (-88.4, 2.1)):
        x = np.r_[np.linspace(19.7, 10.2, 11), 9.75, 9.45, 9.12, 8.80, 8.42, 8.20, 7.80, 7.4, 6.2, 3.1, 0, -3.1, -6.2, -7.4, -7.80, -8.20, -8.42, -8.80, -9.12, -9.45, -9.75, -10.3, -10.9]; y = Y_SOL + .03 + .055 * (1 + np.sin(1.7 * x + ph)) * (np.abs(x) > 9.9) * np.clip((19.9 - np.abs(x)) / 1.2, 0, 1) + (y_sol(x) - Y_SOL); q = np.stack([x, y], 1)
        bo = lambda sx, xa: [(xa + sx * (.10 + .15 * math.sin(math.radians(w))), Y_SOL + .24 + .145 * math.cos(math.radians(w))) for w in (-140, -95, -50, -5, 40, 85, 130, 165)]      # la sangle fait le tour de l'anneau et revient, cousue sur elle-meme
        q = np.r_[[(18.35, Y_SOL + .235), (19.2, Y_SOL + .225)], np.array(bo(1, 20.30))[::1], [(20.0, Y_SOL + .055)], q, [(-11.1, Y_SOL + .055)], np.array(bo(-1, -11.32))[::-1], [(-10.6, Y_SOL + .225), (-9.95, Y_SOL + .235)]]; d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); n = np.stack([d[:, 1], -d[:, 0]], 1); n *= np.where((d[:, :1] < 0), 1, 1); s += RB.ruban(np.c_[q, np.full(len(q), a)], np.c_[n, np.zeros(len(q))], "sangle_sombre", section=lg)
        xk = 15.65; yk = float(np.interp(-xk, -x, y)); M = repere((xk, yk + .03, a), (0, 1, 0), (-1, 0, 0)); p += bloc(rect(1.62, 1.36, .12, pas=30), 0, .10, .03, "alu_brosse").T(M) + bloc(rect(1.18, 1.00, .10, .13, 0, 30), .20, .31, .05, "noir_satin", bas=.03).T(M) + somme([bloc([(-.34, w * .59 - .05), (.36, w * .59 - .05), (.36, w * .59 + .05), (-.34, w * .59 + .05)], .08, .30, .02, "alu_brosse").T(M) for w in (-1, 1)]) + tige(-.62, .62, .07, 10, "acier_nu", .015).T(M @ tra(-.12, 0, .19) @ G.rot("X", 90)) + somme([bloc([(x_ - .025, -.40), (x_ + .025, -.40), (x_ + .025, .40), (x_ - .025, .40)], .30, .335, .012, "noir_satin").T(M) for x_ in (.36, .46, .56)])      # boucle a came : semelle, joues, axe, levier strie
    L.append(d_(s, "SOUTE_SANGLES", FU, "Deux sangles d'arrimage tissées, passées dans les anneaux et cousues, par-dessus la bosse", "[R] présence ; [E] tracé et couleur", (0, 5, 0), atlas="R", ouvert=1))
    L.append(d_(ann + p, "SOUTE_ARRIMAGE", FU, "Quatre anneaux d'arrimage vissés dans le plancher et les boucles à came des deux sangles", "[R] présence ; [E] forme, places", (0, 5, 0))); return L''' + t[k:]
rem("""an = G.tore(0, .47, .075, 14, 5, "inox"); pl = bloc(rect(1.15, .92, .22, pas=45)""", """an = G.tore(0, .47, .075, 18, 6, "inox"); pl = bloc(rect(1.15, .92, .22, pas=30)""")
# ------------------------------------------------ calculateur : dos contre le mur jamais vu
rem("""    L.append(d_(p.T(M), "SOUTE_CALCULATEUR", FU, "Calculateur du moteur (FADEC, voies A et B) sur sa platine, contre la paroi droite du coffre", "[O] dans le coffre avant, manuel 7.6.4 ; [E] forme, taille et place exacte", (-6, 0, 0), densite=.7))""", """    L.append(d_(ouvre(p.T(M), vers=(-1, 0, 0)), "SOUTE_CALCULATEUR", FU, "Calculateur du moteur (FADEC, voies A et B) sur sa platine, contre la paroi droite du coffre", "[O] dans le coffre avant, manuel 7.6.4 ; [E] forme, taille et place exacte", (-6, 0, 0), densite=.6, ouvert=1))""")
rem("""    L.append(d_(p.T(M), "SOUTE_DCTU", FU, "Boîtier de collecte et de transmission des données du moteur (DCTU), à côté du calculateur", "[O] dans le coffre avant, relié au FADEC, manuel 7.6.4 ; [E] forme, taille et place exacte", (-6, 0, 0), densite=.7))""", """    L.append(d_(ouvre(p.T(M), vers=(-1, 0, 0)), "SOUTE_DCTU", FU, "Boîtier de collecte et de transmission des données du moteur (DCTU), à côté du calculateur", "[O] dans le coffre avant, relié au FADEC, manuel 7.6.4 ; [E] forme, taille et place exacte", (-6, 0, 0), densite=.6, ouvert=1))""")
# ------------------------------------------------ prise de parc : noeuds peints a part
rem("""L.append(d_(tole_plate(KC, C, [loc(trou)], -.08, 0, (1.05, 2.3), "fuselage_ext", "noir_satin", "fuselage_ext"), "GPU_TRAPPE_PEAU", TR, "Trappe de la prise de parc, au bas du flanc gauche du capot : elle s'ouvre vers le bas et pend", "[M] F-HAHF, N330KT, LVYd", (9, -7, 0)))""", """L.append(d_(tole_plate(KC, C, [loc(trou)], -.08, 0, (1.05, 2.3), "fuselage_ext", "noir_satin", "fuselage_ext"), "GPU_TRAPPE_PEAU", TR, "Trappe de la prise de parc, au bas du flanc gauche du capot : elle s'ouvre vers le bas et pend", "[M] F-HAHF, N330KT, LVYd", (9, -7, 0), atlas="D"))""")
rem("""    L.append(d_(p + N[1] + N[3], "GPU_TRAPPE_CADRE", TR, "Face intérieure de la trappe : bord tombé, bande brune à deux lignes claires, boîtier clair du loquet, nœuds de charnière", "[M] LVYd boîtier et lignes ; [P] F-HAHF bande ; [E] bord tombé", (6, -5, 0), densite=.8))""", """    L.append(d_(N[1] + N[3], "GPU_TRAPPE_NOEUDS", TR, "Nœuds mobiles de la charnière de la trappe de parc, peints comme le capot", "[M] F-HAHF", (6, -5, 0), atlas="D")); L.append(d_(N[0] + N[2] + N[4], "GPU_BAIE_NOEUDS", FU, "Nœuds fixes de la charnière de la trappe de parc, peints comme le capot", "[M] F-HAHF", (-6, 3, 0), atlas="D"))
    L.append(d_(p, "GPU_TRAPPE_CADRE", TR, "Face intérieure de la trappe : bord tombé, bande brune à deux lignes claires, boîtier clair du loquet", "[M] LVYd boîtier et lignes ; [P] F-HAHF bande ; [E] bord tombé", (6, -5, 0)))""")
rem("""    L.append(d_(p + N[0] + N[2] + N[4], "GPU_BAIE", FU, "Baie de la prise de parc : cornet de tôle, feuillure avec son joint, nœuds fixes de la charnière", "[M] ouverture ; [E] profondeur et parois", (-6, 3, 0), densite=.7)); return L""", """    L.append(d_(p, "GPU_BAIE", FU, "Baie de la prise de parc : cornet de tôle, feuillure avec son joint", "[M] ouverture ; [E] profondeur et parois", (-6, 3, 0), densite=.7)); return L""")
# ------------------------------------------------ cable de parc allege, fiche plus ronde
rem("""n = 22; t = np.linspace(0, 2 * PI, n, endpoint=False)""", """n = 28; t = np.linspace(0, 2 * PI, n, endpoint=False)""")
rem("""P = trace(P, 5.0, 2.6)""", """P = trace(P, 8.0, 4.0)""")
rem("""q = balaye(P + .285 * s, .275, 14, "silicone_orange") + balaye(P - .285 * s, .275, 14, "silicone_orange")""", """q = balaye(P + .285 * s, .275, 12, "silicone_orange") + balaye(P - .285 * s, .275, 12, "silicone_orange")""")
rem("""(10, -12, 0), densite=.7)]""", """(10, -12, 0), densite=.55)]""")
# ------------------------------------------------ vis du panneau du filtre : decalcomanies posees sur la vraie tole
rem("""L.append(d_(T.seme(T.vis_fraisee(.36, "inox"), [M @ G.rot("Z", 41 * i) for i, M in enumerate(T.reperes(k, q, sur_tole(X, k.normale(q), .18)))]), "CARB_VIS", FU, "Seize vis à tête fraisée du panneau du filtre à carburant", "[M] dix ou onze vues sur LVYd et F-HAHF ; [E] bord intérieur", (0, -6, 0), niv=1, densite=1.3, ouvert=1))""", """N_ = k.normale(q); h = sur_tole(X, N_, .18); L.append(d_(tetes([(X[i] + N_[i] * h[i], N_[i], 41 * i) for i in range(len(X))], .36), "CARB_VIS", FU, "Seize vis à tête fraisée du panneau du filtre à carburant", "[M] dix ou onze vues sur LVYd et F-HAHF ; [E] bord intérieur", (0, -6, 0), atlas="U", ouvert=1))""")
open(F, "w", encoding="utf-8", newline="\n").write(t); print("ok", len(t))
