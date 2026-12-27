# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from remplace import remplace
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier", "aile"); essai = "essai" in sys.argv
remplace(A + "/pieces_aile_peau.py", [
('un rang tous les 32 mm au plus et 2,4 degres dans le quart avant', 'un rang tous les 32 mm au plus et 3,2 degres dans le quart avant'),
('int(np.searchsorted(t, t[k] + 2.4)), 1499)', 'int(np.searchsorted(t, t[k] + 3.2)), 1499)'),
('s[(s > z0 + .5) & (s < z1 - .5)]', 's[(s > z0 + .28) & (s < z1 - .28)]'),
('trous = [allege(t) if k not in dict(cadres) else', 'trous = [allege(t, .008) if k not in dict(cadres) else'),
('p = T.moulure(PEAU, ligne(G.OUVERTURE_TRAIN + G.OUVERTURE_TRAIN[:1], "b", 2.5)[:-1], [(.18, -.014), (-.025, -.014), (-.025, -.13), (-.005, -.13), (-.005, -.014)], "composite_blanc", boucle=False, bord=(3., 3.));', 'p = T.moulure(PEAU, allege(ligne(G.OUVERTURE_TRAIN + G.OUVERTURE_TRAIN[:1], "b", 2.5)[:-1], .006), [(.18, -.014), (-.025, -.014), (-.025, -.13), (-.005, -.13), (-.005, -.014)], "joint_noir", boucle=False, bord=(9., 9.));'),
('"""bord plie de l\'ouverture du train : anneau clair en retrait,', '"""bord plie de l\'ouverture du train : anneau noir en retrait (le jour autour des portes fermees se lit comme un trait sombre et fin [M] N961PG, N850BN),'),
], essai)
