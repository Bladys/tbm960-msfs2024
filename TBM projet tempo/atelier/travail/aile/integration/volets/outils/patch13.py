# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/volets/outils"); sys.dont_write_bytecode = True
from patch1 import patch
patch("pieces_aile_mecavolet.py", [
    ('bord([(0, j) for j in range(m)][::-1], EXT, 290); q = Piece()\n', '''bord([(0, j) for j in range(m)][::-1], EXT, 290); q = Piece()
    T3 = []      # carres gauches coupes ici par leur petite diagonale : la pose des vis se fait sur la surface qui sera vraiment dessinee
    for f, u, x in zip(F, U, X):
        a, b, c, d = (np.array(V_[i]) for i in f); T3 += [(tuple(f[i] for i in t), [u[i] for i in t], x) for t in (((0, 1, 2), (0, 2, 3)) if np.linalg.norm(a - c) <= np.linalg.norm(b - d) else ((0, 1, 3), (1, 2, 3)))]
    F, U, X = (list(z) for z in zip(*T3))
'''),
    ('L = J[-1] * 1.0; L[:, 0] += 2.6;', 'L = J[-1] * 1.0; L[:, 0] += 2.6; L[[0, -1], 1] -= 4.0;'),
])
