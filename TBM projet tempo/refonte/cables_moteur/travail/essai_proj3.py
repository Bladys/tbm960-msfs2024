import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/cables_moteur/travail"); sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/essais/cables_moteur/src")
from base_cm import *
from proj import *
import pieces_bati as B
T = [np.asarray(q, float) for q in B._tresse_bras()]
for q in T: print((q[0].round(2), q[1].round(2), (-3.85 - q[2]).round(2)), png("865d", [q])[0].round(), png("865g", [q])[0].round(), png("906", [q])[0].round())
print("coude :")
for u, w in ((1200, 498), (1250, 498), (1275, 487), (1270, 455), (1259, 425), (1258, 395), (1268, 375), (1300, 365), (1330, 362)):
    print((u, w), [(s, *croise("865d", u, w, "s", s).round(2).tolist()[:2]) for s in (64.0, 64.4, 64.8, 65.2, 65.6)])
