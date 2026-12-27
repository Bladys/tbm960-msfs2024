exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr/cabine/outils/patch3.py", encoding="utf-8").read().split('patch("pieces_fus_vitrage.py"')[0])
b = [l for l in open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr/cabine/travail/poche.txt") if l.startswith("BORNES")][0].split(); y0, y1 = round(float(b[1]) - .15, 2), round(float(b[2]) + .15, 2); print("decoupe", y0, y1); assert -12 < y0 < y1 < 3.8
patch("pieces_fus_cabine.py", [
("""    R_ = (YP + .02, -12.5, -9.0, -5.0, -1.0, 2.0, 4.5); G = np.array([[(_peau_x(v, -113.45, 1, d), v, -113.50) for d in (-2.66, -1.6, -.64)] for v in R_]); p += feuille(G, G + [0, 0, .12], "garniture_noire")          # retour en travers, du panneau vers la peau, devant le montant avant de la porte pilote
""",
"""    for R_ in (np.linspace(YP + .02, %s, 4), np.linspace(%s, 4.5, 3)): G = np.array([[(_peau_x(v, -113.45, 1, d), v, -113.50) for d in (-2.66, -1.6, -.64)] for v in R_]); p += feuille(G, G + [0, 0, .12], "garniture_noire")          # retour en travers, du panneau vers la peau, devant le montant avant de la porte pilote ; coupe autour de la poche du bras de la porte
""" % (y0, y1)),
("""[(A_JO - .55, -2.41), (A_JO + .55, -2.41), (A_JO + .55, -2.33), (A_JO - .55, -2.33)], G_, 9.4, 10.6, n=(7, 6), fin="garniture_noire")""", """[(A_JO - .55, -2.36), (A_JO + .55, -2.36), (A_JO + .55, -2.28), (A_JO - .55, -2.28)], G_, 10.9, 10.6, n=(10, 10), fin="garniture_noire")"""),
("""(g(-239.4), 239.4), (13.8, 239.3), (14.60, 233.0),""", """(g(-239.47), 239.47), (13.8, 239.47), (14.60, 233.0),"""),
])
patch("pieces_fus_vitrage.py", [
("""((w - .06, 0 * a - .07), (w + .15, 0 * a - .355), (w + .155, 0 * a - .56),""", """((w - .06, np.where(np.arange(len(a)) > len(a) - 4, -.11, -.075)), (w + .10, 0 * a - .262), (w + .14, 0 * a - .56),"""),
])
