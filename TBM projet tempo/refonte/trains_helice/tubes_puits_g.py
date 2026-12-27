from tubes import *
L, n0 = charge_comp(["AILE_GAUCHE"], ["TRAIN_GAUCHE"])
A = L[:n0]; B = L[n0:]
def pres(c):
    m = c["V"].mean(0); return c["mat"] == "TBM960_TRAIN_PRINCIPAL" or (.85 < m[0] < 2.25 and -4.45 < m[2] < -3.55 and -.70 < m[1] < -.25)
P = [c for c in A if pres(c)]; print("pieces du puits", len(P), "triangles", sum(len(c["T"]) for c in P))
from collections import Counter
print(Counter((c["noeud"], c["mat"]) for c in P))
R, mal = rapport(P + B + [c for c in A if not pres(c)], len(P), "PUITS DE L'AILE GAUCHE")
