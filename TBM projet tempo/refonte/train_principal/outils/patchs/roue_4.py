# pieces_aile_roue_princ.py : triangles que l'oeil ne regrette pas (fleche toujours sous .15 mm pour la jante, .31 mm pour la bande de roulement)
R = [
('NB, NF, NE, NT = 64, 60, 44, 20                           # segments : bande de roulement (fleche .27 mm)', 'NB, NF, NE, NT = 60, 60, 44, 20                           # segments : bande de roulement (fleche .31 mm)'),
('''e, t, c = profil_pneu(); D = [(q, 0) for q in e + t] + [(q, 1) for q in c]; D = [((w, r, NE if n == NF else n), z) for (w, r, n), z in D] +''', '''e, t, c = profil_pneu(); D = [(q, 0) for q in e + t] + [(q, 1) for q in c]; D = [((w, r, NE if n == NF and r < 7.7 else n), z) for (w, r, n), z in D if r != 5.6] +'''),
('N = 48; n0 = 24; H = 48; K = 72; p = tournee(', 'N = 48; n0 = 24; H = 36; K = 64; p = tournee('),
('(-2.08, 1.072), (ZPO, 1.072)], [H] * 4 + [24] * 4,', '(-2.08, 1.072), (ZPO, 1.072)], [48] + [H] * 3 + [24] * 4,'),
('"ROUEP_FREIN_CORPS", 3000, "frein_gris"', '"ROUEP_FREIN_CORPS", 2650, "frein_gris"'),
('s = revolution([(.02, 0), (.02, .142), (.125, .142), (.145, .118), (.145, 0)], 6, "cadmium_jaune", seuil=20)', 's = revolution([(-.01, .142), (.125, .142), (.145, .118), (.145, 0)], 6, "cadmium_jaune", seuil=20)'),
('a("VIS_CLAVETTES", v, R, JANTE, "Vis des clés, têtes percées pour le fil à freiner", "[P] N101NX ; [E] taille", -2, niv=1)', 'a("VIS_CLAVETTES", v, R, JANTE, "Vis des clés, têtes percées pour le fil à freiner", "[P] N101NX ; [E] taille", -2, niv=1, ouvert=1)'),
('p = p.T(T); p.angle = ang      # arrondi', 'p = garde_sens(p.T(T)) if k.get("ouvert") else p.T(T); p.angle = ang      # arrondi'),
]
