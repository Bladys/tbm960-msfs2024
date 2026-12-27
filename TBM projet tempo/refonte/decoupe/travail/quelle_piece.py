import sys, os
sys.path.insert(0, "refonte/decoupe")
from essai_niveaux import *
g = geo(); k = np.nonzero((g.modele == "TBM960_CABINE"))[0]; a = g.aire[k] * 1e6
for x in (4478.7, 6353.2, 2508.9):
    j = k[np.abs(a - x) < .1]; print(x, [(g.pieces[g.Q[i]]["nom"], g.X[i].round(3).tolist(), g.normale[i].round(3).tolist()) for i in j])
px = np.load(D + "/loin.npy").sum(0)
for x in (4478.7, 6353.2, 2508.9):
    j = k[np.abs(a - x) < .1]; print(x, "pixels vus de loin", px[j], "garde", g.vu[j])
