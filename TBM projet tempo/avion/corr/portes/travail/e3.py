from rempl import rempl
rempl("pieces_fus_coffre.py", [
 ('def gachette(C, zb, xc, pivot, rp, lp, cale, r0=3.2):', 'def gachette(C, zb, xc, pivot, rp, lp, cale, r0=3.2, fin="inox"):'),
 ('p = Piece().ajoute(np.r_[np.concatenate(L), [[xc, 0, 0]]], F_, U, "inox")', 'p = Piece().ajoute(np.r_[np.concatenate(L), [[xc, 0, 0]]], F_, U, fin)'),
 ('K.PIVOT_GACHETTE, .062, .25, (-.36, .26, -.32, -.09))\n    for (R, av), k, mot in zip(PENES', 'K.PIVOT_GACHETTE, .062, .25, (-.36, .26, -.32, -.09), fin="alu_brut")          # loquets plus clairs que la peinture grise voisine [M] F-HAHF, N960DH\n    for (R, av), k, mot in zip(PENES'),
])
rempl("pieces_fus_porte_pilote.py", [
 # --- encadrement presque noir
 ('    p = file_(s, PR, "gris_boitier", True)\n', '    p = file_(s, PR, "fond_vis", True)                                                                                       # paroi presque noire [M] F-HAHF, 960 blanc, N960DH\n'),
 ('        p = p + file_(z, PR, "gris_boitier")\n', '        p = p + file_(z, PR, "fond_vis")\n'),
 ('(.48, -2.28), (.42, -1.93), (.16, -1.33), (.16, -.84)], "gris_boitier")', '(.48, -2.28), (.42, -1.93), (.16, -1.33), (.16, -.84)], "fond_vis")'),
 ('6, "gris_boitier", seuil=80); M = []', '6, "fond_vis", seuil=80); M = []'),
 ('paroi de la baie peinte en gris ardoise, ferrures', 'paroi de la baie peinte en gris presque noir, ferrures'),
 ('gr = gr + bande(a, b, "gris_boitier", 3.4,', 'gr = gr + bande(a, b, "fond_vis", 3.4,'),
 ('"""Habillage des montants : clair en haut, gris ardoise en bas,', '"""Habillage des montants : clair en haut, gris presque noir en bas,'),
 ('libelle="Habillage gris ardoise du bas des deux montants,', 'libelle="Habillage gris presque noir du bas des deux montants,'),
 ('l\'habillage est clair au-dessus, gris ardoise au-dessous [M]', 'l\'habillage est clair au-dessus, gris presque noir au-dessous [M]'),
 # --- habillage clair : une seule transition longue de part et d'autre du coin haut arriere
 ('(49.0, HH), (56.6, HH), (59.6, HA), (59.81, HA), (60.42, HV), (62.1, HV), (63.6, HT), (71.0, HT)', '(49.0, HH), (54.8, HH), (60.6, HV), (62.0, HV), (66.8, HT), (71.0, HT)'),
 ('def cadre():\n    L = []; en = []\n', 'def pas_clair():\n    """abscisses de l\'habillage clair, les memes pour la paroi qui le borde : les deux surfaces, tres proches, ne se croisent pas."""\n    a, b = s_y(Y_CLAIR_AR, True), s_y(Y_CLAIR_AV, False); g = np.r_[np.linspace(DEMI_REC, DEMI_BANDE, max(2, math.ceil((DEMI_REC - DEMI_BANDE) / .15) + 1)), .35 * DEMI_BANDE]\n    return pas_s(a, b, pas=1.3, tol=.012, fin=.55, plus=[c + e * v for c in S_RECEPT for e in (-1, 1) for v in g])\n\n\ndef cadre():\n    L = []; en = []\n'),
 ('zc = pas_s(s_y(Y_CLAIR_AR, True), S_RECEPT[0] - DEMI_REC, pas=2.6, tol=.02, fin=.55); s = np.sort(np.r_[s[(s < zc[2] - .3) | (s > zc[-1] - .1)], zc[2:-1]])          # memes abscisses que l\'habillage dans le coin : les deux surfaces, tres proches, ne se croisent pas',
  'zc = pas_clair(); zc = zc[(zc > zc[1] + .01) & (zc < S_RECEPT[0] - DEMI_REC - .01)]; s = np.sort(np.r_[s[(s < zc[0] - .3) | (s > zc[-1] + .3)], zc])'),
 ('gc = .012 + .3 * np.maximum(P0[:, 0] + .02, 0)', 'gc = .040 + .1 * np.maximum(P0[:, 0] + .02, 0)'),
 ('(P0[:, 0] + gc + .058, P0[:, 1] - .07)', '(P0[:, 0] + gc + .028, P0[:, 1] - .07)'),
 ('m = np.stack([(q[:, 0] + .012 - .005) / 2,', 'm = np.stack([(q[:, 0] + .040 - .005) / 2,'),
 ("ec[0] for e in (-1, 1) for v in np.r_[np.linspace(ec[1], ec[2], max(2, math.ceil((ec[1] - ec[2]) / .15) + 1)), .35 * ec[2]]] if ec else (); s = pas_s(a, b, pas=pas, tol=.02, fin=.55, plus=plus); PR =",
  "ec[0] for e in (-1, 1) for v in np.r_[np.linspace(ec[1], ec[2], max(2, math.ceil((ec[1] - ec[2]) / .15) + 1)), .35 * ec[2]]] if ec else (); s = pas_clair() if fin == \"garniture_claire\" else pas_s(a, b, pas=pas, tol=.02, fin=.55, plus=plus); PR ="),
 # --- phare de givre
 ('gobelet(ct(-.03), -.68, -.08, "phare_platine")          # bride sous la peau, parois, platine gris sombre', 'gobelet(ct(-.03), -.68, -.08, "anodise_gris")          # bride sous la peau, parois, platine anodisee gris lavande ; l\'eclat vient des optiques [P] icelight'),
 ('op = [((.415, .225), .30), ((.735, .62), .305), ((.235, .70), .275)]; di = []', 'op = [((.415, .235), .345), ((.735, .62), .335), ((.235, .70), .325)]; di = []'),
 ('    v = T.vis_fraisee(.25, "vis_peinte", n=10, h=.002); q = [', '    l, e = .078, .019; v = extrusion([(l, -e), (l, e), (e, e), (e, l), (-e, l), (-e, e), (-l, e), (-l, -e), (-e, -e), (-e, -l), (e, -l), (e, -e)], -.015, .003, fin="fond_vis"); q = ['),
 # --- vis de la garniture haute, a cheval sur la glace
])
