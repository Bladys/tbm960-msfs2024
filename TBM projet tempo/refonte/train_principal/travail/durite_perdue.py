import sys; sys.dont_write_bytecode = True
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/trains_helice")
from composantes import *
for m in ("TRAIN_GAUCHE",):
    K = [c for c in composantes(m) if "FLEXIBLE" in c["noeud"]]
    for c in K: print(m, c["noeud"], len(c["T"]), "tri", c["V"].mean(0).round(4).tolist() if len(c["T"]) > 5 else (c["V"].round(5).tolist()))
