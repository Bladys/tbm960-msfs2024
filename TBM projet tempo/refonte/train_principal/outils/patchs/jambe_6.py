# pieces_aile_jambe.py, tour 4 : grands ronds a 40 facettes, joint sans jour contre le chrome, anneaux du flexible serres dans les coudes, chapeau du sommet court [M] photo Daher b, bout du bossage tourne, bouchon de mastic irregulier
R = [
('''BASE = np.array([G.X_JAMBE, G.Y_BAS_FUT, G.A_JAMBE]); MJ = tra(*BASE)''',
 '''def rond(profil, n, fin, **k): return _rev(profil, n, fin, **k)                          # grands ronds vus de pres : nombre de facettes impose


BASE = np.array([G.X_JAMBE, G.Y_BAS_FUT, G.A_JAMBE]); MJ = tra(*BASE)'''),
('''    return rh([(-.035, RC + .028), (-.035, 1.64), (-.015, 1.69), (.10, 1.69), (.10, RC + .028)], 44, "joint_noir", ferme=True)''',
 '''    return rond([(-.035, RC + .006), (-.035, 1.64), (-.015, 1.69), (.10, 1.69), (.10, RC + .006)], 40, "joint_noir", ferme=True).T(AXH)'''),
('''def p_vis_fut():
    """vis laiton de l'ame et graisseur de la patte du compas"""
    M = repere(P(-.12, 3.30, 2.78), (-1, 0, 0), UY); q = revolution([(0, 0), (0, .215), (.10, .215), (.13, .19), (.13, .105), (.06, .105), (.06, 0)], 16, "bronze").T(M)
''',
 '''def p_vis_fut():
    """vis laiton de l'ame, bout tourne du bossage avant et graisseur de la patte du compas"""
    M = repere(P(-.12, 3.30, 2.78), (-1, 0, 0), UY); q = revolution([(0, 0), (0, .215), (.10, .215), (.13, .19), (.13, .105), (.06, .105), (.06, 0)], 16, "bronze").T(M)
    M = np.array([[1.0, 0, KU, U0], [0, 1.0, 0, 3.62], [0, 0, 1.0, 0], [0, 0, 0, 1.0]]); q = q + rond([(5.16, .43), (5.17, .4765), (5.37, .5165), (5.46, .498), (5.53, .428), (5.555, .341), (5.555, 0)], 24, "train_laque", seuil=70).T(M)      # bout du bossage, a .005 au-dessus de la fonderie : rond et non a facettes
'''),
('''def p_flexible():
    Q = MV.courbe(0.0); L_ = longueur(Q); s = np.linspace(0, L_[-1], 2 * MV.N_OS - 1); r =''',
 '''def anneaux(C, n, plancher=.10, lisse=5):
    """places des n anneaux d'un flexible, en fractions de sa longueur : serrees la ou il plie dans un de ses etats C, laches ailleurs"""
    s = np.linspace(0, 1, 241); k = np.zeros(len(s))
    for Q in C: L_ = longueur(Q) / longueur(Q)[-1]; t = np.gradient(np.stack([np.interp(s, L_, Q[:, i]) for i in range(3)], 1), axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; k = np.maximum(k, np.linalg.norm(np.gradient(t, axis=0), axis=1))
    k = np.convolve(np.pad(k, lisse, mode="edge"), np.ones(2 * lisse + 1) / (2 * lisse + 1), "valid"); k = k + plancher * k.max(); u = np.r_[0, np.cumsum((k[1:] + k[:-1]) / 2)]; return np.interp(np.linspace(0, 1, n), u / u[-1], s)


def p_flexible():
    Q = MV.courbe(0.0); L_ = longueur(Q); s = anneaux([MV.courbe(v) for v in (0, .25, .5, .75, 1.0)], 2 * MV.N_OS - 1) * L_[-1]; r ='''),
('''def p_chrome(): return rh([(HE + 12.40, 0), (HE + 12.40, RC - .02), (HE + 12.42, RC), (9.97, RC), (9.97, 0)], 48, "chrome_dur")''',
 '''def p_chrome(): return rond([(HE + 12.40, 0), (HE + 12.40, RC - .02), (HE + 12.42, RC), (9.97, RC), (9.97, 0)], 40, "chrome_dur").T(AXH)'''),
('''def p_joint_collier(): return rh([(12.52, RC + .012), (12.52, 1.59), (12.885, 1.59), (12.915, 1.54), (12.915, RC + .012)], 44, "joint_noir", ferme=True)''',
 '''def p_joint_collier(): return rond([(12.52, RC + .004), (12.52, 1.59), (12.885, 1.59), (12.92, 1.55), (12.935, 1.47), (12.925, RC + .004)], 40, "joint_noir", ferme=True, seuil=60).T(AXH)      # memes facettes que le chrome, qu'il touche : aucun jour clair entre les deux'''),
('''q = bloc([(x * 1.45, y * 1.3) for x, y in C], -.06, .10, .05, "caoutchouc_gris").T(M) + bloc([(x * .85 - .16, y * 1.0) for x, y in C], .08, .28, .07, "caoutchouc_gris").T(M) + bloc([(x * .55 + .28, y * .75) for x, y in C], .08, .20, .05, "caoutchouc_gris").T(M)''',
 '''q = mastic([(-.44, -.04), (-.38, -.27), (-.18, -.40), (.06, -.36), (.20, -.16), (.38, .02), (.64, .20), (.58, .31), (.24, .31), (-.10, .30), (-.34, .20)], (-.13, -.06), .24, "caoutchouc_gris").T(M)      # masse grise irreguliere, sa queue vers le haut et l'exterieur [M] photo Daher b'''),
('''def p_bouchons_bas():
''',
 '''def mastic(C, o, h, fin):
    """bouchon de mastic modele a la main : contour ferme quelconque, dome irregulier vers le point o"""
    B = np.array(courbe(C, 2)); o = np.array(o, float); n = len(B); t = np.arange(n) * 2 * math.pi / n; V = []
    for e, z, b in ((1.0, -.06, 0), (1.03, .03, 0), (.98, .10, .012), (.84, .17, .026), (.52, h * .93, .034)): V += [(*q, z + b * math.sin(3 * a + 1.0) + .6 * b * math.sin(5 * a)) for q, a in zip(o + (B - o) * e, t)]
    V.append((*o, h)); u = longueur(np.vstack([B, B[:1]])); F = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(4) for i in range(n)] + [(4 * n + i, 4 * n + (i + 1) % n, 5 * n) for i in range(n)]
    lu = np.array(V)[:, :2]; w = lambda f: [(u[f[0] % n], -.2), (u[f[0] % n + 1], -.2), (u[f[0] % n + 1], -.08), (u[f[0] % n], -.08)] if f[0] < n else [tuple(lu[i] * 1.1 + 40) for i in f]; q = Piece().ajoute(np.array(V), F, [w(f) for f in F], fin); return garde_sens(q)


def p_bouchons_bas():
'''),
('''[(1.88, .41), (1.88, .565), (1.99, .58), (2.005, .565), (2.005, .41)], 24, "acier_sombre", ferme=True)''',
 '''[(1.88, .41), (1.88, .565), (1.99, .58), (2.005, .565), (2.005, .41)], 26, "acier_sombre", ferme=True)'''),
('''    for s in cotes: q = q + revolution([(1.88''', '''    for s in cotes: q = q + rond([(1.88'''),
('''balaye(souple(f, .7), .03, 4, "gaine_noire").T(MCH)''', '''balaye(allege(souple(f, .12), 11, .9), .03, 5, "gaine_noire").T(MCH)'''),
('''    """empilage du sommet, le long de u : bague acier percee, collier sombre entre les oreilles, chapeau ; boulon [M] photo Daher b"""''',
 '''    """empilage du sommet, le long de u : bague acier percee, collier sombre entre les oreilles, chapeau court : bande claire puis bout arrondi mat et sombre ; boulon [M] photo Daher b"""'''),
('''fins=["noir_satin"] * 4 + ["acier_usine"] + ["noir_satin"] * 5, ferme=True, seuil=25).T(M)''', '''fins=["acier_sombre"] * 4 + ["acier_usine"] + ["acier_sombre"] * 5, ferme=True, seuil=25).T(M)'''),
('''    q = q + revolution([(.62, 0), (.62, .55), (.65, .565), (.72, .565), (.74, .50), (.90, .495), (1.12, .45), (1.32, .36), (1.48, .24), (1.60, .10), (1.63, 0)], 22, "acier_usine", seuil=30).T(M)''',
 '''    q = q + rond([(.62, 0), (.62, .55), (.65, .565), (.72, .565), (.74, .505), (.92, .50), (.94, .475), (1.12, .44), (1.26, .36), (1.35, .25), (1.40, .12), (1.415, 0)], 24, None, fins=["acier_usine"] * 6 + ["acier_phosphate"] * 5, seuil=32).T(M)'''),
]
