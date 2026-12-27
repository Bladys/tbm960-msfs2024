"""Troisieme serie de corrections du cote gauche, d'apres la comparaison r1 avec la video. A n'executer qu'une fois (copie d'avant : neuf_avant3)."""
import os, ast
D = os.path.dirname(os.path.abspath(__file__))
class F:
    def __init__(s, n): s.n = os.path.join(D, n); s.t = open(s.n, encoding="utf-8").read(); s.k = 0
    def r(s, a, b, k=1):
        assert s.t.count(a) == k, (os.path.basename(s.n), s.t.count(a), a[:110]); s.t = s.t.replace(a, b); s.k += 1
    def entre(s, a, b, neuf, garde_fin=True):
        assert s.t.count(a) == 1, (os.path.basename(s.n), s.t.count(a), a[:110]); i = s.t.index(a); j = s.t.index(b, i + len(a)); s.t = s.t[:i] + neuf + (s.t[j:] if garde_fin else s.t[j + len(b):]); s.k += 1
    def ecrit(s):
        ast.parse(s.t); open(s.n, "w", encoding="utf-8", newline="\n").write(s.t); print(os.path.basename(s.n), s.k, "corrections")
A, B = F("neuf/nouveau_a.py"), F("neuf/nouveau_b.py")
# ------------------------------------------------------------------ constantes
A.r("S_COURROIES = (61.85, 62.60)                       # plans des courroies : compresseur, alternateur", "S_COURROIES = (61.85, 60.62)                       # plans des courroies : compresseur ; alternateur, juste derriere le boitier d'accessoires\nAXE_DEM = (4.4, 2.1)                               # demarreur-generateur et ses deux poulies")
A.r("R_TUBE = .60; R_BRAS = .64 ", "R_TUBE = .68; R_BRAS = .64 ")
A.r("(15.6, 13.6, .62), (17.6, 12.2, .82), (17.0, 13.6, .42), (9.4, 13.4, .68), (13.3, 12.9, .62), (19.0, 8.0, .42)", "(15.6, 13.4, .60), (17.6, 12.2, .82), (15.25, 14.45, .40), (13.2, 14.4, .44), (14.3, 13.9, .44), (18.3, 10.7, .42)")
A.r("(19.3, -11.9, .68), (18.0, -12.4, .62))", "(19.3, -11.9, .72), (18.0, -12.4, .62), (15.0, -12.4, .72))")
# ------------------------------------------------------------------ arceau
A.r('''def bati_moteur():
    """Berceau en tubes''', '''def _contour_arceau():
    """Axe de l'arceau (x, y), ferme, de bas en bas par la gauche : dessus plat, coins larges, flancs a peine galbes, bas rond. Releve sur trois images de la video."""
    g = lambda a: math.radians(a); H = [(5.5 + 5.25 * math.cos(g(a)), 7.05 + 5.25 * math.sin(g(a))) for a in np.linspace(0, 90, 13)]; b = np.array(polaire(R_ARCEAU, -36)); P = [np.array([10.75, 7.05]), np.array([10.95, 1.9]), np.array([12.81, -3.1]), b]
    F_ = [tuple((1 - t) ** 3 * P[3] + 3 * t * (1 - t) ** 2 * P[2] + 3 * t * t * (1 - t) * P[1] + t ** 3 * P[0]) for t in np.linspace(0, 1, 12)[:-1]]
    G = [polaire(R_ARCEAU, a) for a in np.linspace(-90, -36, 13)[:-1]] + F_ + H + [(2.75, 12.3), (0.0, 12.3)]; return np.array(G + [(-x, y) for x, y in G[-2::-1]])


def _arc(th):
    """Point de l'arceau vu du centre sous l'angle th, tangente et distance au centre."""
    C = _contour_arceau(); a = np.unwrap(np.arctan2(C[:, 1], C[:, 0])); a = a - 2 * math.pi * round((a[0] + math.pi / 2) / (2 * math.pi)); t = math.radians((th + 90) % 360 - 90); r = float(np.interp(t, a, np.hypot(C[:, 0], C[:, 1]))); f = lambda u: np.array([math.cos(u), math.sin(u)]) * float(np.interp(u, a, np.hypot(C[:, 0], C[:, 1])))
    d = norme(np.array([*(f(t + .02) - f(t - .02)), 0.0])); return np.array([r * math.cos(t), r * math.sin(t), A_S - S_ARCEAU]), d, r


def bati_moteur():
    """Berceau en tubes''')
A.r('''    p = tore(A_S - S_ARCEAU, R_ARCEAU, R_TUBE, 72, 12, BLANC); s_ = Piece()''', '''    p = balaye(np.array([(x, y, A_S - S_ARCEAU) for x, y in _contour_arceau()]), R_TUBE, 14, BLANC, bouts=False); s_ = Piece()''')
A.r('''        p = p + balaye(droite(*T["haut"]), R_BRAS, 18, BLANC, bouts=False) + balaye''', '''        p = p + balaye(np.array([T["haut"][0], _au(T["haut"], 67.3)[0], V(c * 21.0, 10.74, 70.9)]), R_BRAS, 18, BLANC, bouts=False) + balaye''')
A.r('''        for q in (T["haut"][0], T["bas"][0]):
            n_ = norme((q[0], q[1], 0)); p = p + revolution([(-1.05, .59), (-.95, .72), (.95, .72), (1.05, .59)], 16, BLANC).T(repere(q, np.cross(n_, (0, 0, 1))))''', '''        for q in (T["haut"][0], T["bas"][0]):
            q, t, _ = _arc(math.degrees(math.atan2(q[1], q[0]))); p = p + revolution([(-1.05, .67), (-.95, .80), (.95, .80), (1.05, .67)], 18, BLANC).T(repere(q, t))''')
i = A.t.index("    for th in (-2, 178, 58, 122):"); j = A.t.index("    return p, s_", i)
A.t = A.t[:i] + '''    for th in (-2, 182, 72, 108):                                                                                          # silentblocs : du plat de fixation du moteur a l'arceau
        M = radial(S_ARCEAU + .19, th); R_ = _arc(th)[2]; k = (R_ - R_TUBE + .16 - 10.08) / 1.72; z = lambda u: 10.08 + (u - 10.08) * k
        s_ = s_ + bloc(rect(2.35, 2.35, .35), 9.63, 9.76, .03, "acier_usine").T(M) + revolution([(9.74, 1.02), (10.02, 1.02), (10.08, .96), (10.08, .7)], 26, "acier_usine").T(M)
        s_ = s_ + revolution([(10.06, .90), (10.06 + .06 * k, 1.20), (z(10.75), 1.20), (z(10.81), .90)], 26, "gaine_noire", seuil=70).T(M) + revolution([(z(10.79), .7), (z(10.79), 1.0), (z(11.05), 1.0), (z(11.12), .9), (z(11.80), .84)], 26, "acier_usine").T(M)
        s_ = s_ + (ecrou(.38, tige_=.15) + revolution([(-.16, .62), (0, .62)], 16, "acier_usine")).T(radial(S_ARCEAU + .19, th, R_ + R_TUBE + .02))
''' + A.t[j:]; A.k += 1
A.r('''        for th in ((63.5, 78.8, 38.4) if c > 0 else (116.5, 141.6)):                                                          # liens de l'arceau
            q = np.array([*polaire(R_ARCEAU, th), A_S - S_ARCEAU]); t = np.array([-math.sin(math.radians(th)), math.cos(math.radians(th)), 0]); e = (*polaire(1, th), 0)
''', '''        for th in ((65.7, 82.4, 38.6) if c > 0 else (114.3, 141.4)):                                                          # liens de l'arceau
            q, t, _ = _arc(th); e = np.cross(t, (0, 0, 1)); e = e * np.sign(e @ q)
''')
# ------------------------------------------------------------------ tubes de prelevement
A.r("V(11.2, 9.75, 35.75), V(12.75, 9.0, 35.35), C1 - D1 * 3.25", "V(11.3, 9.86, 35.75), V(12.82, 9.08, 35.33), C1 - D1 * 3.25")
A.r('revolution([(0, .52), (.02, .74), (.12, .80), (1.20, .80), (1.32, .72), (1.34, .52)], 24, "noir_satin", seuil=35).T(repere(_bas(47.15), d))', 'revolution([(0, .51), (.02, .60), (.10, .64), (.16, .73), (.34, .73), (.40, .64), (.92, .63), (.98, .73), (1.16, .73), (1.22, .62), (1.34, .51)], 28, "inox", seuil=30).T(repere(_bas(47.15), d))')
A.r("    # ligne basse : manchon noir, collier, clapet, collier", "    # ligne basse : raccord coulissant en inox, collier, clapet, collier")
A.entre("    a, b = V(18.95, -3.80, 37.3), L(-.10, -3.32, -.45); d = norme(b - a);", "    # sonde noire a bague bleue", '''    a, b = V(18.95, -3.80, 37.3), L(-.10, -3.32, -.45); d = norme(b - a); a = a - d * .8; p = p + balaye(droite(a + d * 2.9, b), .155, 12, "or_anodise") + (revolution([(0, 0), (0, .19), (.05, .215), (1.50, .215), (1.56, .18), (1.56, .13), (2.2, .13)], 16, "inox", seuil=35) + six_pans(.46, .22, fin="visserie", z0=1.66, deux_faces=True) + six_pans(.50, .90, fin="nickel", z0=2.12, deux_faces=True)).T(repere(a, d)) + tore(0, .53, .10, 22, 8, "visserie").T(repere(L(0, -3.32, 0), Q[:3, 1]))
''')
# ------------------------------------------------------------------ gousset et coin avant bas de la baie
A.entre("    # gousset vertical derriere le coude en U, deux lumieres ovales, etiquette jaune", "    return p\n", '''    # gousset vertical derriere le coude en U : il passe sous la gaine de l'alternateur ; une lumiere ovale, un trou, etiquette jaune
    X = repere(V(13.50, 0, 36.0), (1, 0, 0), (0, 0, -1)); c = adouci([(-3.1, -2.9), (-2.6, -3.6), (0, -3.6), (1.6, -2.6), (2.0, -2.0), (3.1, -2.0), (3.1, -.95), (1.4, -.25), (.3, .32), (-1.4, 1.08), (-3.1, 1.55)], .18); p = p + bloc(c, 0, .10, .02, f, trous=[adouci([(-1.42, -.95), (-.80, -.95), (-.80, -.10), (-1.42, -.10)], .28)[::-1], cercle(.21, -2.55, .75, 16)[::-1]]).T(X) + boite((-3.1, -3.0), (-2.9, 1.5), (-.62, .05), f, .02).T(X)
    p = p + bloc(rect(1.55, .46, .04, 2.2, -1.48), .10, .125, .01, "jaune_vif").T(X) + aux(rivet(.10), [(-2.85, y) for y in (-2.4, -1.3, -.2)] + [(-.2, -3.2), (.9, -2.7), (-1.7, -3.3)], .10).T(X)
    # coin avant bas de la baie, derriere le joint : platine verte sur le cadre avant, carter creme moule a deux vis, bouton noir a deux points blancs
    Y = repere(V(0, 0, 32.02), (0, 0, -1), (1, 0, 0)); c = adouci([(19.05, .82), (19.62, 5.9), (16.3, 5.9), (16.95, .80)], .32)                    # x vers la gauche de l'avion, y vers le bas, z vers l'arriere
    p = p + bloc(c, 0, .08, .02, f).T(Y) + bloc(adouci([(18.42, 1.50), (18.95, 4.4), (18.95, 6.7), (16.35, 6.7), (16.80, 1.42)], .34), .08, .26, .06, "mastic_creme", bas=.02).T(Y)
    p = p + bloc(adouci([(18.72, 3.82), (18.80, 6.9), (15.75, 6.9), (16.45, 3.78)], .52), .20, 1.38, .30, "mastic_creme", bas=.02).T(Y) + bloc(adouci([(17.95, 1.95), (18.15, 4.1), (17.0, 4.1), (17.25, 1.9)], .40), .20, .62, .22, "mastic_creme", bas=.02).T(Y)
    for x, y in ((18.10, 1.72), (18.62, 4.62), (16.98, 1.70)):
        p = p + (revolution([(.24, .25), (.30, .25), (.32, .22), (.32, .1)], 18, "bronze") + bombee(.17, "cadmium_jaune").T(tra(0, 0, .31))).T(Y @ tra(x, y, 0))
    E = Y @ tra(19.92, 2.92, -.12); p = p + revolution([(0, .46), (.20, .46), (.26, .40), (.27, 0)], 26, "gaine_noire", seuil=35).T(E) + aux(revolution([(.26, .065), (.285, .06), (.29, 0)], 10, "peinture_blanche"), [(-.12, -.17), (.02, .17)], 0).T(E)
''')
A.ecrit()
# ================================================================== seconde moitie
# alternateur : flasque arriere plus large, un seul ventilateur a pales repliees, poulie courte
B.r("(57.27, 2.5), (57.30, 2.66), (57.95, 2.67), (58.20, 2.62), (58.36, 2.40), (58.42, 1.9), (58.42, 1.0)", "(57.27, 2.5), (57.30, 2.70), (57.86, 2.72), (57.90, 2.88), (57.95, 2.92), (58.26, 2.92), (58.32, 2.88), (58.36, 2.60), (58.42, 1.9), (58.42, 1.0)")
B.entre("    # deux ventilateurs minces a bord clair, moyeu", "    # bornes avant : deux goujons", '''    # ventilateur : disque plein a bord clair, pales triangulaires repliees vers le carter
    for k in range(9):
        N = M @ rot("Z", 40 * k + 14); p = p + extrusion([(2.05, 58.52), (2.84, 58.60), (2.86, 59.02), (1.75, 59.02)], -.022, .022, fin="acier_sombre").T(N @ np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]))
    p = p + revolution([(59.00, .8), (59.00, 2.84), (59.02, 2.90), (59.06, 2.92)], 64, "acier_sombre", seuil=30).T(M) + revolution([(59.06, 2.92), (59.09, 2.90), (59.10, 2.82)], 64, "alu_brut").T(M) + revolution([(59.10, 2.82), (59.10, .8)], 64, "acier_sombre").T(M) + revolution([(58.4, .82), (59.70, .82)], 24, "acier_sombre").T(M)
    # poulie doree : deux joues, petite gorge, gorge noire de la courroie, joue et ecrou au fond d'un lamage
    e = S_COURROIES[1]; g = "or_anodise"
    p = p + revolution([(59.55, .6), (59.55, 1.32), (59.60, 1.40), (59.92, 1.40), (59.97, 1.30), (60.03, 1.30), (60.08, 1.40), (60.30, 1.40), (60.36, 1.32)], 44, g, seuil=30).T(M) + revolution([(60.36, 1.32), (60.40, 1.16), (e + .22, 1.16), (e + .26, 1.32)], 44, "gaine_noire").T(M)
    p = p + revolution([(e + .26, 1.32), (e + .32, 1.40), (e + .58, 1.40), (e + .64, 1.34), (e + .64, .74), (e + .50, .70), (e + .50, .40)], 44, g, seuil=30).T(M) + (tige(-.1, .10, .42, 20, "acier_usine") + ecrou(.50, .26, tige_=.10)).T(M @ tra(0, 0, e + .46)) + aux(bombee(.10, "rouge_vif"), [polaire(.95, 35), polaire(.95, 52)], e + .64).T(M)
''')
# courroies : deux poulies de rayons differents sur l'axe du demarreur
B.entre('    """Courroies : large et plate vers le compresseur, trapezoidale vers l\'alternateur."""', "    return p\n", '''    """Courroies : large et plate vers le compresseur ; etroite, devant elle, vers l'alternateur."""
    p = Piece()
    for c, r, rd, s, l, e in ((AXE_CLIM, 2.30, 2.57, S_COURROIES[0], .42, .13), (AXE_ALT, 1.18, 1.80, S_COURROIES[1], .20, .15)):
        a = [(*AXE_DEM, rd), (*c, r)]; ext = enveloppe([(x, y, q + e) for x, y, q in a], 48); inn = enveloppe(a, 48)
        p = p + extrusion(ext, A_S - s - l, A_S - s + l, [inn], "gaine_noire")
''')
B.r('''# ================================================================== durites et harnais du compartiment
''', '''def demarreur_generateur():
    """Demarreur-generateur sur la semelle gauche du boitier d'accessoires. Devant lui, sur le meme axe, la poulie cannelee de l'alternateur puis la large poulie du compresseur."""
    M = repere(pe(*AXE_DEM, 0), (0, 0, -1), (0, 1, 0)); g = [(60.50, 1.2), (60.53, 1.72), (60.58, 1.86), (60.63, 1.86)]
    for i in range(9):
        g += [(60.665 + .085 * i, 1.76), (60.705 + .085 * i, 1.86)]
    p = revolution(g + [(61.46, 1.86), (61.50, 1.5), (61.54, 1.5)], 52, "acier_usine", seuil=20).T(M) + revolution([(61.54, 1.5), (61.55, 2.60), (61.58, 2.70), (61.60, 2.70), (61.62, 2.55), (62.47, 2.55), (62.49, 2.70), (62.53, 2.70), (62.57, 2.58), (62.60, 2.1), (63.48, 2.0), (63.55, 2.1)], 52, "acier_sombre", seuil=30).T(M)
    p = p + collier_v((M @ np.array([0, 0, 63.95, 1]))[:3], (0, 0, -1), 2.55, .5, tete=(.2, 1, 0), fin="inox")
    p = p + revolution([(63.6, 2.0), (63.75, 2.62), (64.2, 2.72), (64.25, 2.95), (64.5, 3.02), (68.4, 3.02), (68.5, 2.94)], 48, "peinture_noire", seuil=25).T(M) + revolution([(68.48, 2.95), (68.6, 3.05), (69.3, 3.05), (69.4, 2.95), (69.45, 2.5), (69.9, 2.2), (70.35, 1.6), (70.45, 1.2), (70.45, 0)], 48, "alu_brut", seuil=30).T(M)
    for i in range(12):
        p = p + bloc(rect(.42, .60, .12), 3.0, 3.07, .01, "interieur_noir").T(repere((M @ np.array([0, 0, 68.95, 1]))[:3], (M[:3, :3] @ np.array([*polaire(1, 30 * i + 15), 0])), (0, 0, 1)))
    for i in range(8):
        p = p + chc(.17).T(M @ tra(*polaire(2.78, 45 * i + 10), 64.2) @ rot("X", 180)) + chc(.17).T(M @ tra(*polaire(2.7, 45 * i), 69.42))
    # adaptateur vert de la semelle et petit carter beige, visibles entre l'alternateur et le caisson
    p = p + revolution([(57.75, 3.80), (57.80, 3.90), (59.75, 3.72), (59.95, 3.60), (60.05, 3.40)], 52, "primaire_vert", seuil=30).T(M) + bloc(adouci([(6.2, 3.3), (8.35, 3.3), (8.35, 5.15), (6.2, 5.6)], .30), 58.75, 60.42, .12, "boitier_beige").T(np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, A_E], [0, 0, 0, 1.0]])) + aux(bombee(.13, "visserie"), [(8.05, 3.6), (8.05, 4.85), (6.6, 5.1)], 60.42).T(np.array([[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, A_E], [0, 0, 0, 1.0]]) @ np.diag([1, -1, 1, 1.0]))
    # bornier lateral
    N = repere((M @ np.array([0, 0, 66.6, 1]))[:3], (.80, .60, 0), (0, 0, -1)); p = p + bloc(rect(3.1, 2.0, .2), 2.6, 3.35, .06, "noir_satin").T(N)
    for i, x in enumerate((-1.1, -.37, .37, 1.1)):
        p = p + (tige(3.3, 4.05, .13, 8, "cuivre") + ecrou(.24, tige_=0).T(tra(0, 0, 3.38))).T(N @ tra(x, .35)) + balaye(coude([(N @ np.array([x, .35, 3.62, 1]))[:3], (N @ np.array([x, 1.1, 3.75, 1]))[:3], (N @ np.array([x + .2, 1.9, 2.6, 1]))[:3], (N @ np.array([x + 1.6, 2.6, .8, 1]))[:3]], .4), .17 if i % 3 else .22, 8, "gaine_noire")
    return p + bloc(rect(1.9, 1.2, .1), 3.0, 3.05, .015, "plaque_grise").T(repere((M @ np.array([0, 0, 66.4, 1]))[:3], (.98, -.2, 0), (0, 0, -1)))


# ================================================================== durites et harnais du compartiment
''')
# grande gaine rouge plus fine, collier noir au-dessus du coude
B.r("    R = .74; q, P = dur([V(-13.05, -9.3, 54.4)", "    R = .62; q, P = dur([V(-13.05, -9.3, 54.4)")
B.r("    for q in (V(12.5, 7.6, 48.5), V(14.7, -1.0, 41.7)):\n        d = _pres(P, q); r_ = r_ + manchon(P, d - .55, d + .55, R + .10, \"gaine_noire\", 18, .05) + manchon(P, d - .14, d + .14, R + .13, \"inox\", 18, .01)", "    for q, l in ((V(12.5, 7.6, 48.5), .55), (V(14.58, -1.55, 40.7), .78)):\n        d = _pres(P, q); r_ = r_ + manchon(P, d - l, d + l, R + .14, \"gaine_noire\", 18, .07) + manchon(P, d - .14, d + .14, R + .17, \"inox\", 18, .01)")
# gaine du montant arriere : sortie de cloison un peu plus basse
B.r("V(15.6, 13.6, 70.9), V(15.7, 13.7, 68.6), V(15.95, 13.4, 67.0), V(16.35, 12.6, 66.1), V(17.0, 11.2, 65.75)", "V(15.6, 13.4, 70.9), V(15.7, 13.45, 68.5), V(15.9, 13.2, 67.4), V(16.25, 12.6, 66.45), V(17.0, 11.2, 65.80)")
B.r("    K_ = [V(19.0, 8.0, 70.9), V(19.1, 8.0, 69.4), V(19.5, 7.95, 68.25), V(19.95, 7.4, 67.4)]                                 # cable noir couche dans le creux des deux gaines, cote exterieur", "    K_ = [V(18.3, 10.7, 70.9), V(18.75, 10.25, 69.5), V(19.45, 9.2, 68.3), V(20.0, 7.7, 67.45)]                              # cable noir : il descend de la cloison derriere le bras inferieur, puis se couche dans le creux des deux gaines, cote exterieur")
B.entre("    for pts, r2 in (([V(9.4, 13.4, 70.9)", "    # durites roses du circuit", '''    for pts, k, r2 in (([V(13.2, 14.4, 70.9), V(13.1, 14.45, 68.4), V(12.95, 14.35, 67.1), V(12.75, 14.2, 66.1), V(12.5, 13.8, 65.35), V(12.2, 13.2, 65.0), V(11.9, 12.55, 64.85), V(11.2, 11.7, 64.65), V(10.3, 10.6, 64.6), V(9.6, 9.0, 64.9), V(9.0, 7.2, 65.6), V(8.3, 5.9, 66.0), V(7.7, 5.1, 66.1)], V(11.9, 12.55, 64.85), .245),
                       ([V(14.3, 13.9, 70.9), V(14.2, 13.92, 68.4), V(14.05, 13.75, 67.4), V(13.85, 13.45, 66.6), V(13.55, 12.95, 65.95), V(13.2, 12.35, 65.5), V(12.9, 11.95, 65.3), V(12.2, 11.1, 65.25), V(11.3, 9.8, 65.4), V(10.5, 8.0, 66.1), V(9.5, 6.0, 67.0), V(8.0, 4.4, 67.4)], V(12.9, 11.95, 65.3), .245)):
        P = allege(souple(pts, .55), 6.0); d = _pres(P, k); i = int(np.searchsorted(longueur(P), d)); a, _ = au_long(P, d); r_ = r_ + balaye(np.vstack([P[:i], a]), r2, 14, f, lg=10.5); h = h + balaye(np.vstack([a, P[i:]]), .15, 10, "gaine_noire") + manchon(P, d - .35, d + .45, r2 + .015, "gaine_noire", 14, .03)      # gaine rouge pres de la cloison, cable noir nu ensuite
        for e in (3.4, d - 1.3):
            a, t = au_long(P, e); n_ = n_ + ligature(a, t, r2 + .02, (.4, 1, 0))
''')
B.r("V(6.45, 12.85, 54.4), V(6.0, 13.25, 54.5), V(3.6, 13.25, 55.6)", "V(6.45, 12.85, 54.4), V(6.1, 13.25, 54.4), V(3.6, 13.25, 54.9)")
B.r("[V(7.95, 12.85, 54.4), V(7.7, 13.35, 55.1), V(6.3, 13.40, 57.2), V(4.3, 13.35, 59.4), V(3.0, 13.25, 62.6), V(2.5, 13.3, 66.0), V(2.3, 13.3, 70.9)]", "[V(7.95, 12.85, 54.4), V(7.6, 13.35, 54.75), V(5.9, 13.40, 55.75), V(3.8, 13.38, 57.2), V(2.0, 13.3, 59.8), V(1.6, 13.3, 63.0), V(2.0, 13.3, 66.5), V(2.3, 13.3, 70.9)]")
# gaine annelee noire : diametre et pas mesures
B.r('V(13.55, 4.70, 52.7), V(13.35, 5.0, 54.0)], .72, .30, .075, 16, "gaine_noire", .5)', 'V(13.55, 4.70, 52.7), V(13.35, 5.0, 54.0)], .90, .43, .10, 18, "gaine_noire", .5)')
B.r('g = g + _embase(V(16.2, -4.85, 26.2), (0, 1, .35), .72, "alu_brut") + feuillard(V(13.35, 5.0, 53.98), (0, 0, 1), .80, .34, "inox", (.8, .5, 0))', 'g = g + _embase(V(16.2, -4.85, 26.2), (0, 1, .35), .88, "alu_brut") + feuillard(V(13.35, 5.0, 53.98), (0, 0, 1), .92, .34, "inox", (.8, .5, 0))')
# faisceau vert : au ras du bras superieur jusqu'au tirant, puis il monte entre les gaines rouges
B.r("V(18.1, 10.42, 60.4), V(19.25, 10.92, 64.0), V(19.25, 11.65, 65.2), V(18.6, 12.7, 66.0), V(17.7, 13.35, 67.0), V(17.1, 13.6, 68.6), V(17.0, 13.6, 70.9)]", "V(18.1, 10.40, 60.4), V(18.80, 10.66, 62.7), V(18.65, 10.80, 63.9), V(17.8, 11.0, 64.65), V(16.7, 11.45, 65.0), V(15.6, 12.2, 65.4), V(15.0, 12.95, 66.05), V(14.92, 13.45, 66.9), V(15.0, 13.95, 68.2), V(15.25, 14.45, 70.9)]")
B.r('    q, P = dur(G, .22, vt, .6, 12); h = h + q\n', '    q, P = dur(G, .20, vt, .6, 12); h = h + q; d = _pres(P, V(16.7, 11.45, 65.0)); h = h + manchon(P, d - .55, d + .45, .222, "gaine_noire", 12, .02)\n')
B.r("    for k in ((16.85, 9.98, 56.2), (17.45, 10.2, 58.3), (18.6, 10.62, 62.0)):\n        lien(P, V(*k), .235, (0, 1, 0))", "    for k in ((16.85, 9.98, 56.2), (17.45, 10.2, 58.3), (18.6, 10.6, 62.0)):\n        lien(P, V(*k), .215, (0, 1, 0))")
# nappe du bas : bouche creme ouverte, tresses, tube vert a rubans
B.entre("    # nappe du bas : tube creme", "    return r_, g, h, n_", '''    # nappe du bas : conduit creme a bouche ouverte, trois tresses, gros tube vert a rubans ; elle file sous le caisson jusqu'a la cloison
    N_ = [V(13.45, -4.45, 40.75), V(13.5, -5.05, 42.1), V(13.7, -5.8, 43.7), V(14.1, -6.7, 45.6), V(14.9, -7.75, 47.9), V(16.1, -9.4, 50.3), V(17.5, -10.6, 53.2), V(18.8, -10.9, 57.5), V(19.1, -10.9, 64.0), V(19.3, -11.35, 68.0), V(19.3, -11.9, 70.9)]
    P = allege(souple(N_, .7), 6.0); L = longueur(P); a, t = P[0], norme(P[1] - P[0]); h = h + balaye(P, np.interp(L, [0, .5, 1.0], [.66, .62, .50]), 18, "mastic_creme", lg=10.5, bouts=False) + (revolution([(.10, .58), (-.02, .60), (-.05, .655), (-.02, .70), (.12, .70), (.16, .66)], 28, "mastic_creme", seuil=60) + tige(.55, .57, .60, 20, "interieur_noir", 0)).T(repere(a, t))
    for dx, dy, rr, fin in ((-.10, -.80, .17, "tresse_metal"), (-.45, -.72, .17, "tresse_metal"), (-.70, -.42, .15, "gaine_noire")):
        W_ = [V(12.45 + dx * .8, -3.1 + dy, 37.4), V(12.9 + dx * .9, -3.75 + dy, 39.3)] + [np.array(z) + np.array([dx, dy, 0]) for z in N_[1:-2]] + [V(18.1 + dx * .55, -12.0 + dy * .5, 68.4), V(18.1 + dx * .55, -12.1 + dy * .5, 70.9)]; q, X = dur(W_, rr, fin, .7, 10); h = h + q
    q, X = dur([V(13.0, -6.25, 37.9), V(13.3, -6.6, 40.6), V(13.6, -7.05, 43.8), V(14.0, -8.1, 47.0), V(14.4, -9.6, 50.0), V(14.8, -11.4, 53.6), V(15.0, -12.35, 58.0), V(15.0, -12.4, 70.9)], .50, "primaire_vert", .8, 16); h = h + q + revolution([(-.12, .30), (-.10, .56), (.35, .56), (.38, .50)], 20, "nickel", seuil=40).T(repere(X[0], X[1] - X[0]))
    for d, l, fin in ((3.35, .85, "ruban_brun"), (5.6, 1.5, "manchon_rouge"), (9.5, .8, "ruban_brun")):
        h = h + manchon(X, d, d + l, .515, fin, 18, .01)
    for q in (N_[4], N_[8]):
        d = _pres(P, q); a, t = au_long(P, d); M = repere(a, t, (0, 1, 0)); I = np.linalg.inv(M); k = [(0, 0, .50)] + [(*(I @ np.array([*(a + np.array([dx, dy, 0])), 1]))[:2], w) for dx, dy, w in ((-.10, -.80, .19), (-.70, -.42, .17))]; c = lambda e: enveloppe([(x, y, w + e) for x, y, w in k], 14)
        n_ = n_ + extrusion(c(.11), -.34, .34, [c(.02)], "gaine_noire").T(M) + extrusion(c(.14), -.12, .12, [c(.10)], "inox").T(M)
''')
# le soufflet place derriere l'alternateur etait une mauvaise lecture : c'est la poulie cannelee du demarreur
B.r(" ; soufflet derriere l'alternateur.\"\"\"", ".\"\"\"")
B.entre("    # soufflet inox et tube vert, entre le boitier d'accessoires et l'alternateur", "\n\n\ndef ressort_simple", "    return p")
B.ecrit()
# ================================================================== fusion : l'adaptateur du demarreur est maintenant dans la seconde moitie
G = F("fusion.py"); G.entre('i = t.index("[(61.12, 2.5), (61.4, 2.5), (61.45, 2.05)")', 'while "\\n\\n\\n\\n" in t', ""); G.ecrit()
M_ = F("src/pieces_moteur.py")
M_.r("(57.6, 0), (57.6, 3.75), (58.6, 3.62), (60.7, 3.30), (61.05, 3.24), (61.10, 3.18), (61.10, 0)], 48, f, seuil=25).T(repere((4.4, .85, A_E), (0, 0, -1)))", "(57.6, 0), (57.6, 3.75), (58.6, 3.62), (60.2, 3.33), (60.43, 3.26), (60.48, 3.18), (60.48, 0)], 48, f, seuil=25).T(repere((4.4, 2.1, A_E), (0, 0, -1)))")
i = M_.t.index("aux(ecrou(.26, tige_=.10), [polaire(2.85, 60 * i + 10) for i in range(6)], 61.10).T(repere((4.4"); j = M_.t.index("\n", i); print("ancien :", M_.t[i:j]); M_.t = M_.t[:i] + "aux(chc(.16), [polaire(2.92, 60 * i + 10) for i in range(6)], 60.47).T(repere((4.4, 2.1, A_E), (0, 0, -1)))" + M_.t[j:]; M_.k += 1; M_.ecrit()
Z = F("src/decors.py"); Z.r('o=e_(4.4 + .98 * 3.0, .85 - .2 * 3.0, 66.4)', 'o=e_(4.4 + .98 * 3.0, 2.1 - .2 * 3.0, 66.4)'); Z.ecrit()
