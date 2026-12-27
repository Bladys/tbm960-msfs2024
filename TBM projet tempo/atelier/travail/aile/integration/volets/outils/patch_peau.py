# -*- coding: utf-8 -*-
"""pieces_aile_peau.py, fichier partage : remplace ou s'arrete (relu juste avant, ecrit a cote, os.replace)"""
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/volets/outils"); sys.dont_write_bytecode = True
from patch1 import patch
patch("pieces_aile_peau.py", [
    ('_K = G.RAIL_E.pt(-200.0, 289.0, -101.5); TROUS_LONGERON = [(233.5, 2.0, .36), (float(_K[0]), float(_K[1]), .20)]      # arbre du tambour exterieur de l\'aileron, cable du verin externe',
     '_K = G.RAIL_E.pt(-232.8, 291.2, -101.5); TROUS_LONGERON = [(233.5, 2.0, .36), (float(_K[0]), float(_K[1]), .374)]      # arbre du tambour exterieur de l\'aileron ; cable du verin externe : trou de 19 mm au milieu de sa course de 4,5 mm, son passe-fil et son manchon sont dans MVOLET_SUPPORT_E'),
    ('a = G.AILERON_H(x)[:, None] + .003 + (G.LONGERON_AR(x) - G.AILERON_H(x))[:, None] * lin(0, 1, 4)[None]; Xg = np.repeat(x[:, None], 4, 1); Xg[0] = x_dans(FIXE_E, a[0], "h") + .01;',
     'a = G.AILERON_H(x)[:, None] + .026 + (G.LONGERON_AR(x) - G.AILERON_H(x))[:, None] * lin(0, 1, 4)[None]; Xg = np.repeat(x[:, None], 4, 1); Xg[0] = x_dans(FIXE_E, a[0], "h") + .01;'),
    ('lambda x: G.LEVRE_B(x) + .003, COUPE_I, (G.RAIL_E, -117.0), 100)', 'lambda x: G.LEVRE_B(x) + .025, COUPE_I, (G.RAIL_E, -117.0), 100)'),
    ('lambda x: G.AILERON_B0(x) + .003, FIXE_E, "saumon", 400)', 'lambda x: G.AILERON_B0(x) + .025, FIXE_E, "saumon", 400)'),
])
