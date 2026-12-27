import sys, numpy as np
from planche import *
for f in sys.argv[1:]:
    a = np.asarray(ouvre(W + f)); r = (a.min((1, 2)) > 250); c = (a.min((0, 2)) > 250); print(f, a.shape[:2], "lignes blanches", np.flatnonzero(r)[:12], "colonnes", np.flatnonzero(c)[:12])
