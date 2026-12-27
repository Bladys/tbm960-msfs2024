import sys; sys.path.insert(0, sys.argv[1])
import numpy as np, cotes_fuselage as F, tolerie as T
np.set_printoptions(precision=2, suppress=True)
s = open(sys.argv[1] + "/pieces_fus_porte_cabine.py", encoding="utf-8").read(); g = s[s.index("K, CB = F.contour"):s.index("P0, N0 = K.point(C)")]; ns = dict(F=F, np=np, T=T); h = s[s.index("def _allege"):s.index("C = T.serre(_allege")]
exec("K, CB = F.contour('cabine')\n" + h, ns); exec("C = T.serre(_allege(CB, .52), 1.7, 3.3); W = T._dehors(C); L = T.longueur(C); LT = L[-1]\n_sf = np.linspace(0, LT, 1201); _cf = T.au_long(C, _sf); _pf = K.point(_cf)", ns)
print("LT", ns["LT"])
for v in (33, 34, 35.6, 37.2, 37.25, 38, 39, 40.7, 42): print(v, np.array([np.interp(v, ns["_sf"], ns["_pf"][:, i]) for i in range(3)]).round(2))
