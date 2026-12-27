# pieces_aile_puits.py : segments utiles sur les ferrures de porte, plus de pixels sur les bords de porte que l'on voit de pres
R = [
('''def p_col(nom, c, triangles=1000):''', '''def p_col(nom, c, triangles=820):'''),
('''"croix", h=.010, prof=.0055, n=16, fond="vis_peinte")''', '''"croix", h=.010, prof=.0055, n=10, fond="vis_peinte")'''),
('''(.95, .58), (-1.0, .58), (-1.36, .20)], [.35, .1, .1, .45, .5, .5, .35], 36 if k > 0 else 60)]''', '''(.95, .58), (-1.0, .58), (-1.36, .20)], [.35, .1, .1, .45, .5, .5, .35], 45 if k > 0 else 60)]'''),
('''(h, .65 * r), (h + .06, .42 * r), (h + .06, 0)], 12 if r > .3 else 10, "noir_satin", seuil=30)''', '''(h, .65 * r), (h + .06, .42 * r), (h + .06, 0)], 10 if r > .3 else 9, "noir_satin", seuil=30)'''),
('''for z in (-.19, -.10, 0, .10, .19)] + [(.19, r)], 16, "inox_poli", seuil=50).T(N)''', '''for z in (-.19, -.07, .07, .19)] + [(.19, r)], 14, "inox_poli", seuil=50).T(N)'''),
('''tore(0, .13, .018, 8, 4, "inox")''', '''tore(0, .13, .018, 8, 3, "inox")'''),
('''"Porte de jambe : caisson en nid d'abeilles à bord rond", "[M] photo Daher b, vue officielle", (7, 0, 0), densite=.8, ouvert=1, niv=5)''', '''"Porte de jambe : caisson en nid d'abeilles à bord rond", "[M] photo Daher b, vue officielle", (7, 0, 0), densite=.9, ouvert=1, niv=5)'''),
('''"Porte basse : face intérieure à bord en biseau", "[M] photo Daher b", (5, -5, 0), densite=.8, ouvert=1, niv=5)''', '''"Porte basse : face intérieure à bord en biseau", "[M] photo Daher b", (5, -5, 0), densite=1.0, ouvert=1, niv=5)'''),
]
