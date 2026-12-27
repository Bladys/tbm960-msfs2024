# dernier anneau de la peau (module peau, base) et premier anneau du cone : sommets a a = -363.6
from lois import *
g = np.load(W + "/relecture_fus/travail_arriere/geom.npz"); import json
I = json.load(open(W + "/relecture_fus/travail_arriere/geom_pieces.json")); V = g["V"]; F0 = g["F"]; P = g["P"]
for i, x in enumerate(I):
    v = np.unique(F0[P == i]); q = V[v]; m = np.abs(q[:, 2] + 363.6) < .02
    if m.sum() > 3: r = q[m]; r = r[np.argsort(np.arctan2(r[:, 0], r[:, 1] - 18))]; print(x[:2], m.sum(), "sommets a -363.6"); print(np.round(r[(r[:, 0] >= -1e-6)], 3).tolist()[:80])
