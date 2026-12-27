# Applique d'un coup les modifications des deux fichiers ; chaque ancien texte doit etre present une seule fois. Fins de ligne conservees.
J = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/jambe2/src/"
def ed(nom, L):
    b = open(J + nom, "rb").read(); crlf = b"\r\n" in b; t = b.decode("utf-8").replace("\r\n", "\n")
    for a, n in L:
        assert t.count(a) == 1, (nom, t.count(a), a[:90]); t = t.replace(a, n)
    open(J + nom, "wb").write((t.replace("\n", "\r\n") if crlf else t).encode("utf-8")); print(nom, len(L), "modifications, crlf =", crlf)

ed("pieces_train_bas.py", [
 ('''    """Butee mobile : bloc blanc, dessus et haut de la face avant peints en rouge. Haut lu a 14,92 sur la photo de face du TBM 960 (cotes : 15,25)."""
''', '''    """Butee mobile : la seule face avant est peinte en rouge, sur .56 de haut ; flancs et arriere en metal gras brun-gris (147, 130, 105 a cote d'un blanc a 237, 231, 207), pied noirci sur .10, dessus blanc [P] 7b222a [V] film de 2025.
    Haut lu a 14,92 sur la photo de face du TBM 960 (cotes : 15,25)."""
'''),
 ('''    return colonne(c, [(y0, 0), (y1 - .56, 0), (y1 - .03, 0), (y1, .03)], ["train_blanc", "rouge_vif", "rouge_vif"]).T(AXEY)
''', '''    p = colonne(c, [(y0, 0), (14.37, 0), (y1 - .56, 0), (y1 - .03, 0), (y1, .03)], ["acier_phosphate", "acier_chaud", "acier_chaud", "train_blanc"]); g = [p.v[list(f)] for f in p.f]
    p.m = [("rouge_vif" if q[:, 2].min() > y1 - .57 else "train_blanc") if q[:, 1].max() < .032 - z1 and np.ptp(q[:, 2]) > 0 else m for q, m in zip(g, p.m)]; return p.T(AXEY)
'''),
 ('''    """Axe creux d'un pivot : bouts a deux diametres, graisseur au fond du trou gauche [E], mastic au ras de la face ;''', '''    """Axe creux d'un pivot : bouts a deux diametres, seule la tranche du bout reste claire, le lamage et le trou sont brun-noir (71, 62, 45 a 45, 35, 26) [P] N330KT [V] film de 2025 ; mastic au ras de la face ;'''),
 ('''    m, a, n = "mastic_noir", "acier_nu", "acier_phosphate"; ri = ra - .09; t = .212
''', '''    m, a, n = "mastic_noir", "acier_nu", "joint_brun"; ri = ra - .09; t = .212
'''),
 ('''y, z, 20, a, fins=["interieur_noir", n] + [a] * 9 + [n, "interieur_noir"])      # trous brun sombre a fond noir [P] N330KT
    p = p + graisseur((x1 - .51, y, z), UX, n); b0, b1''', '''y, z, 24, a, fins=["interieur_noir"] + [n] * 3 + [a] * 5 + [n] * 3 + ["interieur_noir"])      # trous et lamages brun sombre, fond noir : aucun graisseur ne s'y voit [P] N330KT [V]
    b0, b1'''),
 ('''a = np.radians(np.arange(100, -1, -14)); y0 = 8.258                        # dessous du nez : plan usine puis arrondi du barillet [P]
''', '''a = np.radians(np.arange(100, -1, -14)); y0, yg = 8.258, 8.258 + GORGE                        # dessous du nez : gorge en retrait derriere l'arrondi du barillet [P]
'''),
 ('''for t in a] + [(y0, 2.40), (y0, .4)], [0, .3, .32, .35] + [0] * (len(a) + 2), 12)
''', '''for t in a] + [(y0 + .005, 2.41), (yg, 2.25), (yg, .4)], [0, .3, .32, .35] + [0] * len(a) + [.04, .06, 0], 12)
'''),
 ('''def champ_fourche():
''', '''GORGE = .13                                       # profondeur de la gorge sombre entre l'arrondi du barillet et le croissant : nette sur q49cpv [P], sa profondeur est estimee a l'ombre [E]


def champ_fourche():
'''),
 ('''    """Portee plate en croissant sous le nez de la tete, a peine en relief, entre la paroi et l'arrondi du barillet [P] : piece et champ."""
''', '''    """Portee plate en croissant sous le nez de la tete, entre la paroi et l'arrondi du barillet : son rebord en arc, chanfreine, borde la gorge [P] q49cpv : piece et champ."""
'''),
 ('''return colonne(c, [(-8.36, 0), (-8.241, 0), (-8.235, .006)], ["train_blanc"] * 2).T(M), prisme(c, M, -8.36, -8.235, 0)
''', '''return colonne(c, [(-8.36 - GORGE, 0), (-8.250, 0), (-8.235, .015)], ["train_blanc"] * 2).T(M), prisme(c, M, -8.36 - GORGE, -8.235, 0)
'''),
 ('''"Index de braquage : ses faces rouges montrent la butée à ne pas dépasser au tractage", "[P]",''', '''"Index de braquage : sa face avant rouge montre la butée à ne pas dépasser au tractage", "[P] [V]",'''),
 ('''"Axe creux du compas supérieur, son graisseur et ses joints"''', '''"Axe creux du compas supérieur et ses joints"'''),
 ('''"Axe creux du compas inférieur, son graisseur et ses joints"''', '''"Axe creux du compas inférieur et ses joints"'''),
])

ed("pieces_train_corps.py", [
 # boite du flanc gauche
 ('''    # boite : face avant plate qui se fond dans la jupe, flanc droit jusqu'a l'arete arriere vive, dessus en dos d'ane [P] [C]
    pb = prisme(adouci([(1.04, 1.2), (1.04, 2.56), (.30, 2.60), (-.66, 2.60), (-1.0, 1.75), (-.6, 1.2)], [0, .07, .6, .05, .1, 0]), PXZ, yb, 17.2, .0)
    fb = prisme(adouci([(16.39, -1.4), (16.45, -.66), (16.55, -.24), (16.59, .38), (16.55, .85), (16.46, 1.06), (13.5, 1.06), (13.5, -1.4)], [0, .1, .4, .5, .15, .05, 0, 0]), PYZ, 0, 3.2, .0)
    boite = union(_pres(inter(pb, fb, r=.06), (0, yb, -1.1), (2.65, 16.65, 1.1)), _bande(1), r=.30); g = f
''', '''    # boite : plaque fermee en bas, quatre coins arrondis (.16 a .20), bord bas a .22 du bord de jupe ; flanc arriere droit et arete vive, dessus en dos d'ane [P] [C] [V] film de 2025
    pb = prisme(adouci([(1.04, 1.2), (1.04, 2.56), (.30, 2.60), (-.66, 2.60), (-.66, 1.2)], [0, .10, .6, .04, 0]), PXZ, yb, 17.2, .0)
    fb = prisme(adouci([(16.42, -.66), (16.55, -.24), (16.59, .38), (16.55, .85), (16.47, 1.04), (Y_BORD + .22, 1.04), (Y_BORD + .22, -.66)], [.16, .4, .5, .15, .16, .18, .20]), PYZ, 0, 3.2, .0)
    boite = union(_pres(inter(pb, fb, r=.05), (0, yb, -1.1), (2.65, 16.65, 1.1)), _bande(1), r=.30); g = f
'''),
 ('''d = _u2v(d, boite(P), .10 + .42 * np.clip((z - .72) / .3, 0, 1)); d = _u2v(''', '''d = _u2v(d, boite(P), .05 + .10 * np.clip((z - .72) / .3, 0, 1) + .13 * np.exp(-((z - .19) / .26) ** 2) * np.clip((15.1 - y) / .2, 0, 1)); d = _u2v('''),
 # bossage de la valve : le bas suit le raccord
 ('''[(.28 * math.cos(t), 15.52 + .28 * math.sin(t)) for t in np.linspace(math.pi, 2 * math.pi, 9)] + [(.29, 15.62), (.42, 16.05), (.43, 16.3)]
''', '''[(.28 * math.cos(t), Y_VALVE - .06 + .28 * math.sin(t)) for t in np.linspace(math.pi, 2 * math.pi, 9)] + [(.29, 15.70), (.42, 16.05), (.43, 16.3)]
'''),
 ('''b = [(-.43, 16.3), (-.42, 16.05), (-.29, 15.62)] + ''', '''b = [(-.43, 16.3), (-.42, 16.05), (-.29, 15.70)] + '''),
 ('''Z_VALVE = 2.54                                    # face du bossage de la valve, derriere la jambe [C]
''', '''Z_VALVE = 2.54                                    # face du bossage de la valve, derriere la jambe [C]
Y_VALVE = 15.68                                   # axe du raccord rouge : .77 sous le boulon du bas du bras sur lksn93, .65 a .87 sur N330KT, N960DH et le film de 2025 [P] [V]
'''),
 # filet noir
 ('''        for s in (1, -1): p = p + bavure(repere((s * X_BRAS, y, z), (s, 0, 0), UY), .22, .37, .10, 3.1 * k + s + 5, n=14, a=.13, bas=-.04)
    return reunit("CORPS_MASTIC", o, p, lisse=75.0)
''', '''        for s in (1, -1): p = p + bavure(repere((s * X_BRAS, y, z), (s, 0, 0), UY), .22, .37, .10, 3.1 * k + s + 5, n=14, a=.13, bas=-.04)
    # filet qui bouche le jour entre le patin du corps et le bord avant du bras, face gauche seulement : .07 de large, il se perd sous le boulon du bas [P] N330KT, N960DH [V] film de 2025 ; rien a droite (lksn93)
    p = p + balaye([(.555, 18.12, -2.150), (.555, 17.93, -2.108), (.555, 17.2, -2.112), (.555, 16.44, -2.122), (.555, 16.24, -2.226), (.555, 16.06, -2.320)], .036, 8, "mastic_noir", aplat=(2.75, 1.0, (1, 0, 0)))
    return reunit("CORPS_MASTIC", o, p, lisse=75.0)
'''),
 # trous des butees
 ('''objet(tige(-.2, .16, .095, 14, "bronze", 0).T(''', '''objet(revolution([(-.2, 0), (-.2, .095), (.19, .095), (.19, 0)], 14, fins=["joint_brun", "joint_brun", "interieur_noir"]).T('''),
 ('''    """Equerre d'acier qui coiffe la corne [P] : flanc de contact perce, face avant et son chanfrein peints en rouge."""
''', '''    """Equerre d'acier qui coiffe la corne [P] : flanc de contact perce d'un trou profond et sombre (7b222a), face avant et son chanfrein peints en rouge."""
'''),
 # raccord rouge
 ('''    """Raccord rouge visse dans la paroi arriere de la jupe, sous le bras : embase six pans, coude, embout d'acier a bille tourne vers le bas."""
    x, d0 = -.03, Z_VALVE - 2.35; M = repere((x, 15.55, -d0), (0, 0, -1), UY); rg = "rouge_vif"
    p = (revolution([(2.0, 0), (2.0, .215), (2.36, .215), (2.36, .0)], 12, "acier_nu") + six_pans(.40, .13, fin=rg, z0=2.345) + revolution([(2.46, 0), (2.46, .155), (2.50, .172), (2.62, .172), (2.65, .15), (2.65, 0)], 14, rg)).T(M)
    b = np.array([x, 15.31, -3.05 - d0]); d = norme(np.array([0, -.62, -.40])); p = p + balaye(coude([(x, 15.55, -2.60 - d0), (x, 15.55, -2.88 - d0), tuple(b)], .13), .135, 12, rg)
    return p + (six_pans(.30, .09, fin=rg, z0=-.02) + revolution([(.06, 0), (.06, .095), (.10, .10), (.13, .072), (.15, .072), (.17, .092), (.205, .098), (.24, .07), (.25, 0)], 12, "visserie", seuil=50)).T(repere(tuple(b - d * .05), d, UX))
''', '''    """Raccord rouge visse dans la paroi arriere de la jupe, sous le bras : embase six pans, corps rond court et embout gris fonce, dirige vers le bas de la jambe. Sur le film de 2025 : .51 du bossage au dos, embase .20 x .40, corps .31 x .37, embout de .20 et long de .19 [V]."""
    x, z = -.03, -Z_VALVE; M = repere((x, Y_VALVE, z), (0, 0, -1), UY); rg = "rouge_vif"; g = "gris_boitier"
    p = (six_pans(.40, .19, fin=rg, z0=-.02) + revolution([(.15, 0), (.15, .150), (.185, .165), (.215, .150), (.225, .130), (.34, .130)], 14, rg)).T(M)
    b = revolution([(-.170, 0), (-.160, .055), (-.128, .105), (-.075, .143), (0, .157), (.10, .157), (.165, .150), (.192, .128), (.192, .095)], 16, rg, seuil=50)       # corps rond, d'axe parallele a la jambe
    b = b + revolution([(.180, .098), (.285, .100), (.300, .082), (.322, .082), (.337, .097), (.372, .097), (.385, .080), (.385, 0)], 12, g, fins=[g] * 6 + ["interieur_noir"])
    return p + b.T(repere((x, Y_VALVE, z - .353), (0, -1, 0), UX))
'''),
])
