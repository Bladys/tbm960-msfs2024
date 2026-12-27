# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/volets/outils"); sys.dont_write_bytecode = True
from patch1 import patch
patch("pieces_aile_mecavolet.py", [
    # le dessus du cordon se voit derriere la levre de l'aile quand le volet est sorti : une rangee de plus le ferme en haut
    ('a = P[:, j]; R = [a + [0, .2, sgn * larg], [], [], []]\n', 'a = P[:, j]; R = [a + [0, .2, sgn * larg], [], [], [], a + [0, .24, -sgn * .4]]\n'),
    ('F, U = [], []\n    for r in range(3):\n        for i in range(n - 1): F.append((r * n + i, r * n + i + 1, (r + 1) * n + i + 1, (r + 1) * n + i)[::-sgn]);', 'F, U = [], []\n    for r, r1 in ((0, 1), (1, 2), (2, 3), (4, 0)):\n        for i in range(n - 1): F.append((r * n + i, r * n + i + 1, r1 * n + i + 1, r1 * n + i)[::-sgn]);'),
    ('for e, i, g in ((0, 4 * n, -1), (n - 1, 4 * n + 1, 1)):', 'for e, i, g in ((0, 5 * n, -1), (n - 1, 5 * n + 1, 1)):'),
])
