from atelier import *
import neuf1 as N, numpy as np, pieces_alentour as PA
O = PA.repere(PA.V(18.94, 2.46, 49.98), PA.norme((.23, .24, -.94)), PA.norme((-.97, -.03, -.24))); I = np.linalg.inv(PA._q2())
for p in [(2.12, 0, 0), (2.3, 0, 0), (2.2, 2.0, 1.0), (2.2, -2.0, 1.0), (2.2, 0, -1.7), (2.2, 0, 3.0), (1.95, -1.75, .75)]: print(p, "->", np.round((I @ O @ [*p, 1])[:3], 2))
