def rayon_plenum(s):
    return float(np.interp(s, [30.5, 37.7, 49.3], [9.1, 12.2, R_PLENUM]))


def plenum():
    """Caisson d'air du moteur : levre souple, cone avant, deux viroles et leur joint affleurant, face arriere plane, raccordement inferieur au conduit d'admission."""
    f = "plenum_beige"; KW = dict(souder=0); R = R_PLENUM
    # [V] profil mesure sur 865, 872, 873 et 906 (2 a 3 pixels) : cone de s 30,5 (R 9,1) a s 37,7 (R 12,2), viroles jusqu'a s 49,3 (R 12,1), face arriere plane jusqu'a s 50,4 (R 9,1)
    ext = [(30.50, 9.02), (30.50, 9.10), (37.50, 12.114), (37.62, 12.165), (37.76, 12.195), (37.92, 12.20), (49.04, R), (49.07, R - .035), (49.11, R - .035), (49.14, R), (49.24, R - .005), (49.33, R - .05), (49.38, R - .13), (50.40, 9.13), (50.40, 9.04)]
    inn = [(50.32, 9.04), (49.31, R - .16), (49.26, R - .10), (49.18, R - .08), (37.92, 12.12), (37.70, 12.09), (37.52, 12.03), (30.58, 9.04)]
    o = objet(rev_s(ext + inn, 96, f, ferme=True, seuil=18), "PLENUM", **KW)
    b = objet(extrusion(rect(14.4, 7.4, .8, 0, 45.5), -14.0, -7.4, fin=f).T(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, A_S], [0, 0, 0, 1.0]])), "bas", **KW)      # la decoupe du bac s'arrete avant la face arriere
    r = objet(tige(9.0, 13.6, 2.62, 40, f, 0).T(radial(44.5, 180)), "droite", **KW)
    e = objet(extrusion([(28.0, 7.05), (36.55, 7.50), (36.80, 7.25), (36.80, -4.9), (36.55, -5.2), (28.0, -5.2)], -14.0, 14.0, fin=f).T(np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, A_S], [0, 0, 0, 1.0]])), "flancs", **KW)      # [V] bord superieur de l'echancrure ; [E] son bord bas : passage des fixations du moteur
    booleen(o, [b, r, e]); jette(b, r, e); nettoie(o, .4)
    # levre avant : bande souple brun-noir evasee, un lisere rouge sombre a chaque bord [V] (s 30,25 R 9,48 ; s 30,50 R 9,09)
    arc = lambda prof, fin, **k: somme([rev_s(prof, n, fin, ang0=a, tour=t, **k) for a, t, n in ((52.5, 75, 20), (216.5, 107, 28))])
    p = arc([(30.62, 9.16), (30.47, 9.085), (30.25, 9.47), (30.21, 9.44), (30.42, 9.01), (30.62, 9.05)], "mastic_noir", seuil=30) + arc([(30.55, 9.16), (30.46, 9.145), (30.42, 9.21), (30.47, 9.24), (30.55, 9.19)], "rouge_brique") + arc([(30.30, 9.43), (30.24, 9.52), (30.18, 9.47), (30.20, 9.42)], "rouge_brique")
    # joint central plat, gris-brun, affleurant [V] (s 42,9 a 43,25) ; filet sombre de l'arete arriere ; ni sur la bouche du bac, ni sur la sortie de droite
    for a, t, n in ((-53, 220.5, 60), (192.5, 41, 11)):
        p = p + rev_s([(42.89, 12.13), (42.90, 12.168), (43.24, 12.166), (43.25, 12.13)], n, "joint_brun", ang0=a, tour=t, seuil=60)
    p = p + rev_s([(49.055, R - .026), (49.125, R - .026)], 76, "mastic_noir", ang0=-53, tour=286)
    # raccord inferieur (tole), jonctions, rivets ; derriere la face arriere du plenum, une tole ferme le dessus du bac [E]
    Q = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, A_S], [0, 0, 0, 1.0]]); g = rect(14.5, 10.7, .85, 0, 47.1); h = rect(14.32, 10.52, .78, 0, 47.1)
    p = p + extrusion(_en_u(g, h, 42.0), -13.9, -9.3, fin=f).T(Q) + extrusion(_en_u(rect(15.20, 11.40, 1.0, 0, 47.1), rect(14.44, 10.64, .80, 0, 47.1), 42.42), -13.47, -13.34, fin=f).T(Q)
    p = p + bloc(adouci([(-7.25, 49.4), (7.25, 49.4), (7.25, 52.45), (-7.25, 52.45)], [0, 0, .85, .85]), -9.36, -9.28, .02, f).T(Q)
    p = p + somme([rivet(.11).T(repere(ps(x, -13.34, 47.1 + y), (0, 1, 0))) for x, y in [(sx * 7.42, y) for sx in (-1, 1) for y in np.linspace(-4.1, 4.7, 8)] + [(x, 5.52) for x in np.linspace(-6.4, 6.4, 8)]])
    # vis laiton du cone [V] (9,05 ; 8,0 ; s 37,5)
    p = p + (revolution([(-.05, .20), (.03, .20), (.04, .15)], 14, "cadmium_jaune") + bombee(.13, "cadmium_jaune").T(tra(0, 0, .03))).T(radial(37.31, 41.5, 12.11) @ rot("Y", 23))
    # sortie de la vanne de decharge du compresseur, cote droit
    M = radial(44.5, 180)
    p = p + revolution([(9.05, 2.40), (12.8, 2.40), (12.8, 2.52), (9.05, 2.52)], 40, f, ferme=True).T(M) + revolution([(11.75, 2.5), (11.78, 3.05), (12.14, 3.05), (12.18, 2.5)], 40, f).T(M) + revolution([(12.6, 2.5), (12.6, 2.66), (12.84, 2.66), (12.84, 2.36)], 40, "gaine_noire").T(M)
    p = p + somme([boite((-2.38, 2.38), (y - .04, y + .04), (12.3, 12.75), f).T(M) for y in (-1.4, -.7, 0, .7, 1.4)])
    return o, p + _bride_haute() + _face_arriere_plenum()


#AVANT _bride_haute bride_prelevement
def _bride_haute():
    """Bride du tube haut : tole mince a lobe rond et patte droite, cordon rouge au bord et autour du tube, sur un bossage embouti de la virole."""
    f = "plenum_beige"; M = bride_prelevement(); r_ = "silicone_rouge"
    # [V] contour releve dans le plan de la bride sur 865, 872 et 906 (ecart 0,2 in) ; le cote avant du lobe, sous le tube, est deduit
    c = adouci([(-1.60, -2.18), (.60, -2.0), (.80, -1.62), (.76, -1.02), (.93, -.30), (.98, .50), (.80, 1.42), (.35, 2.20), (-.25, 2.75), (-.95, 2.85), (-1.65, 2.40), (-2.12, 1.50), (-2.27, .45), (-2.12, -.55), (-1.88, -1.25), (-1.82, -1.95)], .22, 30)
    R = 12.2; h = 12.36; V_ = lambda C, z: np.array([_l(M, x, y, z) for x, y in C]); pied = []
    for d, k in ((.16, .0), (.30, .08), (.60, .30), (1.0, .60), (1.5, .86), (2.1, 1.0)):                                     # bossage : il part du bord de la bride et rejoint la virole ; [V] silhouette a R 12,6-12,9 de s 39,7 a 41,2 sur 872 et 906
        pied.append(np.array([_l(M, x, y, -.12 + k * (math.sqrt(max(R * R - (y + 1.9) ** 2, 1)) - .04 - (h - .12))) for x, y in [(min(x, .84 if d < .5 else .86), y) for x, y in rentre(c, -d)]]))      # il s'arrete devant le joint central
    p = loft(pied, f) + bloc(rentre(c, -.18), -.20, -.11, .03, f).T(M)
    p = p + bloc(rentre(c, -.10), -.13, -.02, .035, r_).T(M) + bloc(c, -.05, .03, .02, f).T(M) + aux(revolution([(0, .17), (.02, .17), (.03, .13)], 12, "cadmium_jaune") + bombee(.12, "cadmium_jaune").T(tra(0, 0, .02)), [(-1.45, -1.72), (.42, -1.55)], .03).T(M) + aux(rivet(.09), [(-1.24, 2.20), (.0, 2.12), (.60, 1.02), (.62, -.28)], .03).T(M)
    a = math.radians(46.6); E_ = [_l(M, -.72 + 1.50 * math.cos(t) * math.cos(a) - .90 * math.sin(t) * math.sin(a), .38 + 1.50 * math.cos(t) * math.sin(a) + .90 * math.sin(t) * math.cos(a), .05) for t in np.linspace(0, 2 * math.pi, 33)[:-1]]
    E_ = np.array(E_ + E_[:2]); return p + balaye(E_, .20, 8, r_, bouts=False) + balaye(np.array([_l(M, x, y, .05) for x, y in ((.05, -.45), (.42, -.72), (.80, -1.05))]), .07, 6, r_)


#AVANT _face_arriere_plenum bride_prelevement
def _face_arriere_plenum():
    """Quincaillerie de la face arriere [V] : boulon brun, patte en Z a deux rivets, raccord freine au fil, petit boulon, joint rose en marche."""
    f = "plenum_beige"; k = (50.40 - 49.38) / (R_PLENUM - .13 - 9.13); s = lambda x, y: 49.38 + (R_PLENUM - .13 - math.hypot(x, y)) * k                    # station de la face au droit de (x, y)
    def pose_(x, y, dz=0.0):
        r = math.hypot(x, y); n = norme((k * x / r, k * y / r, -1.0)); return repere(V(x, y, s(x, y)) + n * dz, n, (x, y, 0))
    p = (revolution([(0, .36), (.035, .36), (.05, .34), (.05, .2)], 22, "bronze") + ecrou(.27, .17, tige_=0, fin="bronze").T(tra(0, 0, .04))).T(pose_(.75, 11.65))
    # patte en Z : aile rivetee sur la face, pli, languette qui remonte derriere l'arete de la virole
    M = pose_(-.60, 11.70); X = repere(M[:3, 3], M[:3, 2], (-1, -.08, 0))                                                    # x vers la droite de l'avion, y vers le haut, z vers l'arriere
    p = p + bloc(rect(1.60, .46, .06), 0, .055, .015, f).T(X) + boite((-.80, -.745), (-.23, .23), (0, .40), f, .012).T(X) + bloc(rect(.42, 1.10, .08, -.985, .32), .35, .405, .015, f).T(X) + aux(rivet(.12), [(-.55, .06), (.58, -.06)], .055).T(X)
    # raccord : embase en laiton sur la face, corps en acier couche vers le moteur, fil frein vers le petit boulon
    M = pose_(7.41, 6.63); o = _l(M, 0, 0, .34); d = norme((-.80, -.16, -.58)); X = repere(o, d, (0, 1, 0)); N = pose_(7.96, 6.11)
    p = p + (revolution([(0, .33), (.05, .33), (.06, .25)], 20, "cadmium_jaune") + six_pans(.48, .46, fin="cadmium_jaune", z0=.05, deux_faces=True)).T(M) + (revolution([(-.05, .19), (.26, .19), (.27, .15)], 14, "cadmium_jaune", seuil=40) + six_pans(.40, .52, fin="acier_usine", z0=.26, deux_faces=True) + revolution([(.77, .15), (.84, .15), (.84, .21), (.92, .21), (.92, .15)], 14, "acier_usine", seuil=40) + six_pans(.54, .28, fin="acier_usine", z0=.90, deux_faces=True) + revolution([(1.17, .20), (1.24, .20), (1.26, .14), (1.26, 0)], 14, "acier_usine", seuil=40)).T(X)
    q = _l(X, 0, .21, .52); w = _l(N, 0, .15, .10); p = p + ecrou(.17, tige_=.08, fin="bronze").T(N) + balaye(souple([q, (q + w) / 2 + np.array([.08, -.05, -.22]), w], .15), .016, 5, "visserie")
    # joint rose du bord interieur, avec sa marche au-dessus du voyant [V] (5,38 ; 7,34 ; s 50,4)
    for a0, a1, r in ((56.0, 128.0, 9.13), (-62.0, 53.2, 9.33)):
        T = np.radians(np.linspace(a0, a1, max(4, round((a1 - a0) / 5)))); p = p + balaye(np.array([V(r * math.cos(t), r * math.sin(t), 50.40 - (r - 9.13) * k + .01) for t in T]), .065, 7, "manchon_rose")
    t0, t1 = math.radians(53.2), math.radians(56.0); return p + balaye(np.array([V(9.33 * math.cos(t0), 9.33 * math.sin(t0), 50.35), V(9.13 * math.cos(t1), 9.13 * math.sin(t1), 50.41)]), .065, 7, "manchon_rose")


def bride_prelevement():
    """Plan de la bride du tube haut, tangent a la virole a 53,8 degres : x vers l'arriere, y vers le haut du moteur, z vers l'exterieur ; h = 12,36."""
    return repere(V(5.761, 11.098, 42.0), (.5902, .8073, 0), (0, 0, -1))
