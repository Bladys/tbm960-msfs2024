import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/tuyaux/essais")
from echelle import *
Q = PA._q2(); C2, Y = Q[:3, 3], -Q[:3, 1]
print(echelle("906", C2, Y, 0, 7, 1.0, REF + "e_v_906.png", (930, 560, 1240, 1160), 2.4))
a, b = PA._bas(47.2), PA._bas(37.4); print("ligne basse longueur", np.linalg.norm(b - a))
print(echelle("906", a, b - a, -1, 10, 1.0, REF + "e_b_906.png", (380, 1040, 900, 1440), 3.0))
print(echelle("874", a, b - a, -1, 11, 1.0, REF + "e_b_874.png", (190, 920, 620, 1290), 3.6))
