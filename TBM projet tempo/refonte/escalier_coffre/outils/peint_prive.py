# -*- coding: utf-8 -*-
"""peindre_fus.py avec un feutre de coffre plus fin (essai prive : patine_fus.py est commun). Memes arguments. La fonction ci-dessous est proposee au fichier commun."""
import sys, os
SF = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/fuselage"; sys.path.insert(0, SF); sys.path.insert(1, os.path.dirname(SF)); sys.dont_write_bytecode = True
import numpy as np, patine_fus as PF
from patine import br


def _feutre(F):
    """feutre du coffre avant : gris chine a grain fin ; panneau de porte charbon, meme chine."""
    z = (F.P[..., 2] > -97) & (F.P[..., 2] < -72)
    for f, k, a in (("garniture_grise", .74, .070), ("feutre", 1.0, .10)):
        m = F.est(f) & z
        if m.any(): b = br(F, m, (.05, .05, .07), 1, 153); g = br(F, m, (1.4, 1.4, 3.0), 2, 154); F.c[m] = np.clip(F.c[m] * k * (1 + a * b[m] + .025 * g[m])[:, None], .02, .6); F.orm[..., 1][m] = .92


PF._feutre = _feutre
if __name__ == "__main__":
    import peindre_fus as P, jeux_fus as JF
    P.principal(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else JF.LETTRES)
