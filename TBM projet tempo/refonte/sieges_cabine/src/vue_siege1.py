import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
from lumiere import *
O = MOI + "images/"; G = lambda n, m: n.startswith(("SIE_", "COCKPIT_SIEGES"))
S = charge(["COCKPIT"], scene.FERME, G); S = [s for s in S if "SIE_013" not in s["noeud"] or True]; print(len(S), sum(len(s["V"]) for s in S), sorted({s["mat"] for s in S}))
K = regarde((1.38, .13, -3.36), (.53, -.16, -3.41), .235)
import time; t = time.time()
rend(S, K, 1247, 871, O + "nous_siege_beige.png", x2=1); print("%.1f s" % (time.time() - t))
