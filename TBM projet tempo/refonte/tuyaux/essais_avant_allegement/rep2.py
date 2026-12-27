from atelier import *
import neuf1 as N, numpy as np, pieces_alentour as PA
I = np.linalg.inv(PA._q1())
for n, p in {"base": (16.02, 4.47, 39.55), "c0": (16.35, 4.77, 40.52), "c1": (16.29, 5.15, 41.12), "c2": (16.43, 5.46, 41.78)}.items(): print(n, np.round((I @ [p[0], p[1], -3.85 - p[2], 1])[:3], 2))
