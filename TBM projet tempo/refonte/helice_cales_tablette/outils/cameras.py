# -*- coding: utf-8 -*-
"""Cameras communes aux vues d'avant et d'apres, repere de l'axe de l'helice, en pouces (x gauche, y haut, z vers le nez).
nom : (oeil, but, champ en degres, calage, tour de l'helice en degres, vers le soleil, force du soleil, force du ciel)"""
import math
import numpy as np
pol = lambda r, a, z: np.array([r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z])
c18 = pol(9.2, 18, -.6); r18 = pol(1, 18, 0); t18 = pol(1, 108, 0); Z = np.array([0, 0, 1.0])
VUES = dict(
    face=((6, 13, 101), (0, 0, 0), 62, 86.1, 0, (.9, 1.6, 1.0), 3.2, .8),
    troisquarts=((72, 14, 72), (0, 0, 2), 60, 86.1, 0, (.9, 1.6, 1.0), 3.2, .8),
    decoupe=(c18 + r18 * 9.4 - Z * 3.0 + t18 * 6.5, c18 + r18 * -.4 - Z * .9, 40, 86.1, 0, (1.2, 1.3, .4), 3.2, .8),
    decoupe_ar=(c18 + r18 * 8.8 - Z * 6.8 + t18 * -4.5, c18 + r18 * -1.4 - Z * 1.7, 40, 86.1, 0, (1.2, 1.3, .4), 3.2, .8),
    decoupe_av=(c18 + r18 * 8.6 + Z * 7.6 + t18 * 3.0, c18 + r18 * -.6 - Z * .4, 40, 86.1, 0, (1.2, 1.3, .4), 3.2, .8),
    dos=((52, 26, -58), (4, 4, 0), 58, 19.5, 0, (.9, 1.5, -1.6), 4.0, .8),
    dos_pres=(pol(27, 18, 0) + np.array([4, 10, -26]), pol(27, 18, 0), 62, 19.5, 0, (.35, 1.0, -1.35), 4.0, .8),
    pied_ar=(pol(13, 18, 0) + np.array([5, 4, -11]), pol(11.0, 18, -.5), 46, 19.5, 0, (.5, 1.2, -1.0), 4.0, .8),
    pale_av=(pol(24, 18, 0) + np.array([3, 5, 27]), pol(24, 18, 0), 62, 19.5, 0, (.5, 1.3, 1.2), 3.6, .8),
    contre=(c18 + r18 * 9.0 + Z * 4.5 + t18 * -7.0, c18 + r18 * -2.0 - Z * .2, 38, 86.1, 0, (1.0, .6, 1.4), 3.2, .8),
    arriere=((16, 9, -34), (3.5, 2.0, -3.5), 44, 86.1, 0, (.6, 1.2, -1.2), 3.2, .8),
    nez_pres=((26, 10, 32), (4, 2, 6), 46, 86.1, 0, (.9, 1.6, 1.0), 3.2, .8),
)
