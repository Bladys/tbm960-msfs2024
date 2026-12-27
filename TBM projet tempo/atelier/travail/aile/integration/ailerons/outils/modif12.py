import sys; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons/outils"]
from remplace import applique
FD = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/"
applique(FD + "pieces_aile_gauchissement.py", [
("5,8 mm de jeu devant et 3,4 dehors, presque rien dedans", "5,8 mm de jeu devant et 4,6 dehors, presque rien dedans"),
("xf + e[\"l\"] / 2 - 3.4 * MM; f = -(e[\"avant\"]", "xf + e[\"l\"] / 2 - 4.6 * MM; f = -(e[\"avant\"]"),
("""    # ferrure commandee : semelle a quatre fixations et deux joues, dont les oreilles portent la charniere
""", """    # ferrure commandee : semelle et deux joues, dont les oreilles portent la charniere ; derriere la biellette une paroi en pente les ferme : c'est le rectangle blanc vu de derriere, spoiler leve [M] N2PD, [C] figure 7.4.2 C. Les quatre vis noyees de la semelle restent cachees dedans
"""),
("feraille(MF, [(26, -7.0), (32, -8.6), (36, 13.8), (27, 13.8)], -10.8, 10.8, BLANC)\n", "feraille(MF, [(26, -7.0), (32, -8.6), (36, 13.8), (27, 13.8)], -10.8, 10.8, BLANC) + feraille(MF, [(61.5, -3.2), (102, 11.4), (102, 13.8), (96, 13.8), (60.5, 0.6)], -10.8, 10.8, BLANC)\n"),
("    # boulons : axe des deux charnieres, boulon de la biellette avec sa rotule, ecrous de la semelle\n", "    # boulons : axe des deux charnieres, boulon de la biellette avec sa rotule\n"),
("""    for s, z in ((60, -5.4), (60, 5.4), (92, -5.4), (92, 5.4)): p = p + (six_pans(8 * MM, 4 * MM, fin="cadmium_jaune") + tige(3 * MM, 6.5 * MM, 2.4 * MM, 6, "cadmium_jaune", ch=.01)).T(MF @ tra(s * MM, 13.4 * MM, z * MM) @ rot("X", 90))
""", ""),
])
applique(FD + "pieces_aile_peau.py", [
("np.array([-.05, -.14, -.14])) for l in L]), \"fond_vis\", 960, vers=vers)\n", "np.array([-.012, -.14, -.14])) for l in L]), \"fond_vis\", 960, vers=vers)      # posee .004 in devant la tranche de la peau, qu'elle noircit : sur les photos le trait est noir sur toute sa largeur\n"),
("q.append(rigole([[(x, a), (x, a), (x, a - .26)] for x, a in zip(X, G.SPOILER_AV(X) + av + .003)], (0, 1, -1))); q.append(rigole([[(d + .003, a), (d + .003, a), (d - .125, a)] for a in float(G.SPOILER_AV(d)) + np.array([av, .4, -.02])], (-1, 1, 0)))",
 "q.append(rigole([[(x, a), (x, a), (x, a - .26)] for x, a in zip(X, G.SPOILER_AV(X) + av - .004)], (0, 1, -1))); q.append(rigole([[(d - .004, a), (d - .004, a), (d - .17, a)] for a in float(G.SPOILER_AV(d)) + np.array([av - .004, .4, -.02])], (-1, 1, 0)))"),
])
