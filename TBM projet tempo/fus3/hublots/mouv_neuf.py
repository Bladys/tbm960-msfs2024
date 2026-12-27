# -*- coding: utf-8 -*-
"""Ecrit le nouveau mouvement dans mouv_fus_vitrage.py (l'en-tete, les tables, panneau et pose ; le reste ne change pas)."""
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/hublots/src/mouv_fus_vitrage.py"
t = open(f, encoding="utf-8", newline="").read(); crlf = "\r\n" in t; t = t.replace("\r\n", "\n")


def change(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)


a = t.index("  bascule (0 a 1) :"); b = t.index("numpy seul."); t = t[:a] + '''  bascule (0 a 1) : le panneau tourne de 11 deg vers l'interieur autour de la ligne de ses pieds. Son bord haut glisse alors vers le toit : presque pas de levee avant 7 deg, puis .65 in.
  sortie  (0 a 1) : le siege de droite deborde de 5 in devant l'ouverture : le panneau ne peut pas venir droit vers l'allee. Son bord arriere entre le premier (lacet autour du bord avant bas),
                    il recule de 8 in le long de la paroi pour degager le dossier, puis continue de basculer, haut vers l'allee, et se couche en travers des deux sieges avant [O] "put the emergency exit door inside fuselage" ;
                    la pose finale est un equilibre calcule : quatre appuis sur les deux assises, centre de gravite au-dessus de l'allee. Cles cherchees par calcul entre les pieces de `cabine`, tablette a 10,2 in :
                    jeu de .10 in au depart, dans le cadre (celui des joints de la tablette), puis .13 in et plus.
''' + t[b:]
change('''BASCULE = 15.0; LEVEE = ((0, 3, 4, 5, 6, 7, 8, 9, 10, 12, 15), (0, 0, .05, .10, .13, .18, .25, .40, .55, .75, .92))      # degres -> pouces
''', '''BASCULE = 11.0; LEVEE = ((0, 4, 5, 6, 7, 8, 9, 10, 11), (0, 0, .03, .05, .08, .19, .34, .50, .65))      # degres -> pouces
''')
change('''COIN = np.array([-21.3, 0.0, -172.47])                                                     # bord avant bas du panneau, axe vertical du lacet
''', '''COIN = np.array([-21.3, 0.0, -172.47])                                                     # bord avant bas du panneau, axe vertical du lacet
TRAVERS = np.array([0.0, 6.4, -182.9])                                                     # axe transversal de l'assiette : positif, bord avant vers le bas
''')
a = t.index("#          avancement ;"); b = t.index("POIGNEE = ("); t = t[:a] + '''#          avancement ; x, y, a (pouces) ; lacet, bascule, assiette (degres). Derniere ligne : pose sur les assises
SORTIE = np.array([(0.0, 0.0, .65, 0.0, 0.0, 11.0, 0.0), (.08, -.37, .88, -.17, -9.7, 14.3, 1.8), (.16, -.70, .96, -1.05, -15.1, 16.2, 1.2), (.24, -.88, 1.13, -2.24, -18.8, 17.0, .1), (.32, -.29, 1.25, -3.26, -22.0, 18.1, -.7), (.40, 1.04, 1.38, -4.07, -24.1, 19.6, -.4),
                   (.52, 3.46, .98, -5.26, -25.0, 23.6, .6), (.68, 6.27, -.29, -7.0, -19.9, 32.5, 2.3), (.84, 8.77, -2.81, -8.06, -10.1, 48.1, 5.1), (1.0, 10.92, -6.38, -7.79, 0.0, 72.43, 8.43)])
''' + t[b:]
change('''def panneau(x, y, a, lacet, bascule):
    """matrice du panneau : bascule autour des pieds, lacet autour du bord avant, puis deplacement."""
    return glisse(np.array([x, y, a])) @ F.matrice(COIN, COIN + np.array([0, 1.0, 0]), lacet) @ F.matrice(PIVOT, PIVOT + AXE, -bascule)
''', '''def panneau(x, y, a, lacet, bascule, assiette=0.0):
    """matrice du panneau : bascule autour des pieds, lacet autour du bord avant, assiette autour d'un axe transversal, puis deplacement."""
    return glisse(np.array([x, y, a])) @ F.matrice(TRAVERS, TRAVERS + np.array([1.0, 0, 0]), assiette) @ F.matrice(COIN, COIN + np.array([0, 1.0, 0]), lacet) @ F.matrice(PIVOT, PIVOT + AXE, -bascule)
''')
open(f, "w", encoding="utf-8", newline="").write(t.replace("\n", "\r\n") if crlf else t); print("ok", crlf)
