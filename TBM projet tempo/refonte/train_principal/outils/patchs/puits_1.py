# -*- coding: utf-8 -*-
# pieces_aile_puits.py : planche P, peintures du train, bords de portes fermes et ronds, joints, tranches de la couleur de l'aile
R = [
('BLANC, PEINT, NID, LAQUE = "aile_int_blanc", "fuselage_ext", "nid_blanc", "train_blanc"',
 'BLANC, PEINT, NID, LAQUE = "puits_blanc", "fuselage_ext", "porte_tissee", "train_laque"'),
('H + .1), nom, triangles, "train_blanc", M, .05), M',
 'H + .1), nom, triangles, LAQUE, M, .05), M'),
('''def panneau(nom, C, M, d0=-.05, carte=G.PEAU, m=3.6, **k): return bouge(T.tole(nom, carte, C, d0=d0, d1=0.0, maille=(m, m), bord=(1.9, 1.9), biseau=.012, fin=PEINT, fin_dos=LAQUE, fin_chant="composite_blanc", **k), M)
''',
 '''def panneau(nom, C, M, d0=-.05, carte=G.PEAU, m=3.6, **k):
    """peau exterieure d'une porte et sa tranche, de la couleur du dessous d'aile. Pas de dos : le caisson le couvre jusqu'au bord et ferme la porte a tous les niveaux"""
    return bouge(T.tole(nom, carte, C, d0=d0, d1=0.0, maille=(m, m), bord=(1.9, 1.9), biseau=.012, fin=PEINT, fin_chant=PEINT, dos=False, **k), M)
'''),
('''def caisson(nom, bord, hauteur, plis, M, plateau, maille=3.6, lignes=()):
    """face interieure d'une porte : hauteur(P) au-dessus de la peau pour des points (u, v) ; bord : contour ; plis : lignes ou la pente change ; plateau(P) : vrai sur la partie lisse et brillante, la rampe garde la trame du nid d'abeilles [M] photo Daher b ; lignes : lignes du maillage dans la partie bombee"""
''',
 '''def caisson(nom, bord, hauteur, plis, M, tisse=None, maille=3.6, lignes=()):
    """face interieure d'une porte, peinte et brillante : hauteur(P) au-dessus de la peau pour des points (u, v) ; bord : contour de la porte ; plis : aretes vives ; tisse(P) : vrai la ou le tissage se lit sous la peinture, en relief seul [M] photo Daher b ; lignes : lignes du maillage dans la partie bombee.
    Le bord du caisson finit dans l'epaisseur de la peau exterieure, .05 mm au-dela de sa tranche : la porte est fermee sur tout son tour, sans bande a part"""
'''),
('mi(bord)[::-1], d0=-.07, d1=0.0, maille=(maille, maille), bord=(1.9, 1.9), biseau=.01, fin=NID, dos=False, pliures=[mi(p) for p in plis], aretes=[mi(p) for p in lignes]); me = o.data; u = me.uv_layers[0].data; c = np.array([np.mean([u[l].uv[:] for l in p.loop_indices], 0) for p in me.polygons]); k = c[:, 0] < 3000; k[k] = plateau(mi(c[k])); me.materials.append(matiere(LAQUE))',
 'mi(T.decale(bord, .002))[::-1], d0=-.012, d1=0.0, maille=(maille, maille), bord=(1.9, 1.9), biseau=.012, fin=LAQUE, dos=False, pliures=[mi(p) for p in plis], aretes=[mi(p) for p in lignes]); me = o.data; u = me.uv_layers[0].data; c = np.array([np.mean([u[l].uv[:] for l in p.loop_indices], 0) for p in me.polygons]); k = c[:, 0] < 3000; k[k] = tisse(mi(c[k])) if tisse is not None else False; me.materials.append(matiere(NID)) if k.any() else None'),
('''_BANDE = G.pchip([0, .06, .14, .50, .62, 1.28, 1.42], [.045, .085, .105, .16, .215, .755, .80])      # porte de jambe : comme la basse, un bord colle d'un demi-pouce, un peu bombe, puis la rampe du nid d'abeilles a 39 degres, avec une arete au pied et une au plateau [M] photo Daher b : 1,35 in de large en tout ; vue officielle
''',
 '''_BANDE = G.pchip([0, .012, .04, .10, .20, .36, .52, .70, .95, 1.20, 1.29, 1.36], [.052, .062, .084, .110, .130, .165, .225, .335, .540, .730, .785, .80])      # porte de jambe : un seul gros bord rond et lisse, 1,35 in de large en tout [M] photo Daher b (camera calee), C-GOWX ; il monte de la tranche, s'aplatit, puis rejoint le plateau a 37 degres sans arete vive
'''),
('''_BANDE_B = G.pchip([0, .14, .50, .60, 1.16, 1.27], [.110, .112, .128, .165, .555, .58])      # porte basse : les deux peaux collees sur un demi-pouce (chant de 2 mm), puis la rampe du nid d'abeilles [M] photo Daher b ; des son bord le caisson depasse de .022 le dedans du panneau (.088) : a fleur, les deux teintes scintillaient
''',
 '''_BANDE_B = G.pchip([0, .012, .04, .14, .50, .60, 1.16, 1.27], [.090, .098, .108, .114, .130, .165, .555, .58])      # porte basse : les deux peaux collees sur un demi-pouce (chant de 2 mm), lisses, puis la rampe ou se lit le tissage [M] photo Daher b
'''),
('''    h = lambda P: _BANDE(np.clip(T.distance(P, D), 0, 1.42)); boucle_ = lambda e: (lambda a: np.r_[a, a[:1]])(anneau(D, e)); return panneau("PORTE_JAMBE_PANNEAU", C, J_), caisson("PORTE_JAMBE_CAISSON", anneau(D, .08), h, [boucle_(.56), boucle_(1.35)], J_, lambda P: (T.distance(P, D) > 1.31) | (T.distance(P, D) < .55), 4.6, [boucle_(e) for e in (.67, 1.20)])
''',
 '''    h = lambda P: np.maximum(.060, np.where(T.dedans(P, D), _BANDE(np.clip(T.distance(P, D), 0, 1.36)), 0)); boucle_ = lambda e: (lambda a: np.r_[a, a[:1]])(anneau(D, e)); v = D[D[:, 0] > -51.52][:, 1]; pied = np.stack([np.full(9, -51.50), lin(v.min(), v.max(), 9)], 1)      # sous le caisson, la levre basse : un pouce de peau seule
    return panneau("PORTE_JAMBE_PANNEAU", C, J_), caisson("PORTE_JAMBE_CAISSON", C, h, [], J_, None, 4.6, [boucle_(e) for e in (.10, .32, .56, .92, 1.20, 1.36)] + [pied])
'''),
('.19 + 12.0 * np.maximum(T.distance(P, H, False) - .055, 0)), .110 + recul(P)); bout = np.stack([np.full(9, -(XH - .13)), lin(H[:, 1].min(), H[:, 1].max(), 9)], 1)',
 '.17 + 12.0 * np.maximum(T.distance(P, H, False) - .055, 0)) * T.dedans(P, D), np.maximum(.090, .080 + recul(P))); bout, pied = (np.stack([np.full(9, -(XH - q)), lin(H[:, 1].min(), H[:, 1].max(), 9)], 1) for q in (.13, .095))'),
('caisson("PORTE_BASSE_CAISSON", anneau(D, .05), h, [ligne(.58), ligne(1.24), bout], B_, lambda P: (T.distance(P, L, False) > 1.18) | (T.distance(P, L, False) < .56), lignes=[ligne(.70), ligne(1.10)])',
 'caisson("PORTE_BASSE_CAISSON", C, h, [ligne(.58), ligne(1.24), bout], B_, lambda P: (T.distance(P, L, False) < 1.18) & (T.distance(P, L, False) > .59) & (T.distance(P, H, False) > .13), lignes=[ligne(.10), ligne(.70), ligne(1.10), pied, _marche(0), _marche(.045)])'),
('''    """filet noir en saillie sur le chant ; entre les deux portes,''',
 '''    """levre de caoutchouc noir entre la peau et le caisson : ligne sombre et fine le long du bord, porte ouverte [M] photo Daher e, C-GOWX, et fond sombre du joint, porte fermee ; elle laisse .25 mm au bord plie de l'ouverture. Entre les deux portes,'''),
('''    P = [(-.012, -.008), (.016, -.021), (-.012, -.034)]; k = dict(ferme=False, boucle=False); C = contour_basse()
''',
 '''    P = [(-.012, -.036), (.045, -.056), (.045, -.076), (-.030, -.066)]; Pb = [(-.012, -.070), (.045, -.092), (.045, -.112), (-.030, -.096)]; k = dict(ferme=False, boucle=False); C = contour_basse()
'''),
('garde_sens((T.moulure(G.PEAU, _sans_haut(C, 50.0)[1], P, "joint_noir", bord=(1.9, 1.9), **k) + bande).T(B_))',
 'garde_sens((T.moulure(G.PEAU, _sans_haut(C, 50.0)[1], Pb, "joint_noir", bord=(1.9, 1.9), **k) + bande).T(B_))'),
('''    """quatre paires de vis a 20 mm sur la face exterieure de la porte basse, en ligne avec son bord droit [M] D-FBNV ;''',
 '''    """quatre paires de vis a 20 mm sur la face exterieure de la porte basse, peintes avec elle : seul le relief se voit [P] photo officielle du 960, en ligne avec son bord droit [M] D-FBNV ;'''),
('v = T.vis_fraisee(.34, "visserie", "croix", h=.010, prof=.0055, n=16)',
 'v = T.vis_fraisee(.34, "vis_peinte", "croix", h=.010, prof=.0055, n=16, fond="vis_peinte")'),
('''    def a(nom, p, g, lib, ref, ecl, atlas="J", **k): L_.append(dict(p=p, nom=nom, os_=g, libelle=lib, ref=ref, eclate=ecl, atlas=atlas, **k))
''',
 '''    def a(nom, p, g, lib, ref, ecl, atlas=None, **k): L_.append(dict(p=p, nom=nom, os_=g, libelle=lib, ref=ref, eclate=ecl, atlas=atlas or ("P" if nom.startswith("PUITS_") else "J"), **k))      # planche P : le logement, dans les modeles des ailes ; J : les portes, avec le train
'''),
('avec ses deux fentes et son échancrure vers le vérin", "[M] N850BN, photo officielle du TBM 960", (0, 5, 0), densite=.55)',
 'avec ses deux fentes et son échancrure vers le vérin", "[M] N850BN, photo officielle du TBM 960", (0, 5, 0))'),
('"[M] N850BN ; [P] poli du bord", (0, 9, 0), densite=.55, ouvert=1)', '"[M] N850BN ; [P] poli du bord", (0, 9, 0), ouvert=1)'),
('peints en clair", "[M] photo Daher e, N850BN ; [E] partie avant", H, densite=.5, ouvert=1)', 'peints en clair", "[M] photo Daher e, N850BN ; [E] partie avant", H, ouvert=1)'),
('"[M] N850BN et vue officielle du vérin (goussets) ; [E] pieds avant", H, densite=.6)', '"[M] N850BN et vue officielle du vérin (goussets) ; [E] pieds avant", H)'),
('"[M] vue officielle : x 42,6, 47, 48,1 et 53,4 ; [E] les autres", H, densite=.6)', '"[M] vue officielle : x 42,6, 47, 48,1 et 53,4 ; [E] les autres", H, densite=.9)'),
('''    a("PUITS_RIVETS", p_rivets(), "AILE", "Rivets de l'âme du longeron arrière", "[E]", H, niv=1, densite=.7, ouvert=1)
''', ''),
('"Porte basse : face intérieure à bord en biseau", "[M] photo Daher b", (5, -5, 0), densite=.8, ouvert=1, niv=3)', '"Porte basse : face intérieure à bord en biseau", "[M] photo Daher b", (5, -5, 0), densite=.8, ouvert=1, niv=5)'),
('"Porte de jambe : caisson en nid d\'abeilles à bord en biseau", "[M] photo Daher b, vue officielle", (7, 0, 0), densite=.8, ouvert=1, niv=3)', '"Porte de jambe : caisson en nid d\'abeilles à bord rond", "[M] photo Daher b, vue officielle", (7, 0, 0), densite=.8, ouvert=1, niv=5)'),
('"Porte de jambe, face extérieure", "[M] D-FBNV, photo Daher b", (9, 0, 0), "Y", niv=5)', '"Porte de jambe, face extérieure", "[M] D-FBNV, photo Daher b", (9, 0, 0), "Y", niv=5, ouvert=1)'),
('face extérieure", "[M] D-FBNV, photo Daher b", (7, -5, 0), "Y", niv=5)', 'face extérieure", "[M] D-FBNV, photo Daher b", (7, -5, 0), "Y", niv=5, ouvert=1)'),
]
