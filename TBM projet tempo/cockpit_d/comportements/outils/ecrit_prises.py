# -*- coding: utf-8 -*-
"""Écrit prises.json : les petites zones de clic invisibles, une par commande gênante. Contrôle ensuite avec boites.py.

Mini et maxi en millimètres, dans les axes du modèle (x gauche, y haut, z avant), depuis l'origine du nœud parent au repos."""
import json, os
import numpy as np
ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/") + "/"
FIXE = "COCKPIT_CONSOLE"
P = [  # nœud, parent (None : lui-même), mini, maxi, ce que la main prend
    ("SUP_015", None, (-7.4, -20.6, -6.5), (-1.9, -2.1, 20.0), "bord du cache rouge"),
    ("SUP_011", None, (-43.3, -29.4, -66.8), (43.4, -19.0, -56.0), "le rouleau de la barre"),
    ("CON_001", None, (-41.0, 106.9, -43.8), (22.8, 187.7, -18.1), "le milieu de la boule"),
    ("CON_003", None, (-7.12, -8.83, -9.52), (2.38, 9.17, 9.48), "TO/GA, un peu plus large que le bouton"),
    ("CON_004", None, (-10.5, 8.34, -16.4), (12.5, 16.34, -1.4), "les mots AT DISC sur la crête : du siège gauche, le bouton est caché"),
    ("CON_005", FIXE, (-84.0, 46.0, -3104.0), (-55.0, 84.0, -3035.0), "palette et grille UP, TO, LDG ; fixe"),
    ("CON_006", FIXE, (82.5, 50.0, -3068.0), (94.7, 94.0, -2937.0), "l'arc du volant qui dépasse ; fixe, il tourne sans fin"),
    ("CON_009", None, (-11.5, -19.6, -16.4), (11.5, 3.0, -4.0), "le bout de la garde"),
    ("DRO_007", None, (-12.7, -12.2, -12.2), (9.5, -4.7, 23.5), "le bas de la tirette"),
    ("GAU_017", None, (-9.9, -22.7, -12.2), (9.9, 2.5, -1.1), "la face du cache"),
    ("GAU_029", None, (-10.4, -12.4, -39.4), (6.9, 22.6, -19.8), "la roue du levier"),
    ("VOL_011", None, (-44.4, -3.5, -6.6), (33.3, 38.3, 8.0), "la pince"),
    ("SIE_006_01", None, (-26.0, -23.0, -62.3), (15.2, 273.3, -17.4), "le dessus de l'accoudoir"),
    ("SIE_006_02", None, (-15.2, -23.0, -62.3), (26.0, 273.3, -17.4), "le dessus de l'accoudoir"),
    ("SIE_019_01", None, (7.0, -6.0, -5.0), (16.5, 5.0, 6.0), "PRESS TO TEST, un peu devant le bouton EMERGENCY qui l'entoure"),
    ("SIE_019_02", None, (-16.5, -6.0, -5.0), (-7.0, 5.0, 6.0), "PRESS TO TEST, un peu devant le bouton EMERGENCY qui l'entoure"),
    ("SIE_023_01", None, (42.3, -31.6, 17.8), (51.0, 29.0, 91.6), "le bord de la coupelle"),
    ("SIE_023_02", None, (-51.0, -31.6, 17.8), (-42.3, 29.0, 91.6), "le bord de la coupelle"),
    ("SIE_023_01_MASQUE", None, (-64.7, -89.4, -256.3), (-16.5, -63.8, -42.5), "le dessous du masque"),
    ("SIE_023_02_MASQUE", None, (16.5, -89.4, -256.3), (64.7, -63.8, -42.5), "le dessous du masque"),
]


def principal():
    L = []
    for n, par, a, b, dit in P: a, b = np.array(a, float) / 1000, np.array(b, float) / 1000; L.append(dict(nom=n + "_PRISE", parent=par or n, centre_m=[round(float(x), 5) for x in (a + b) / 2], taille_m=[round(float(x), 5) for x in b - a], prend=dit))
    f = ICI + "prises.json"; json.dump(dict(mode="Pavés invisibles à cliquer (matière CKP_PRISE, sans étiquette Collision). Mètres, axes du modèle, depuis l'origine du parent au repos ; à poser à tous les niveaux où le parent existe.", prises=L), open(f + ".neuf", "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1); os.replace(f + ".neuf", f); print(len(L), "prises")


if __name__ == "__main__": principal()
