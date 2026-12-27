import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from base import *
import pickle
S = etire(ensemble(3.33, 0.0)); G = pickle.load(open(TR + "sources.pkl", "rb")); A = pickle.load(open(TR + "absents.pkl", "rb"))["absent"]
aj = [dict(module="ABSENT", noeud=n, mat="", V=G[n]["tri"][A[n]] * IN, UV=np.zeros((A[n].sum(), 3, 2)), im=None, fac=np.array([1, .05, .8, 1.]), dec=False, trou=False, deux=True) for n in ("FERRURES_VERTES", "TRESSES", "TUBES_PRELEVEMENT", "SILENTBLOCS", "CAISSON_FERRURES", "VANNE_CLOISON")]
S2 = S + etire(aj)
for im, b, k in (("874", (0, 760, 700, 1376), 1.0), ("906", (0, 700, 1000, 1548), .8)):
    o, Q = vue_video(S, im, b, k, deja=True); o2, Q = vue_video(S2, im, b, k, deja=True); q = photo(im, b, k); cote_a_cote([o, o2, q], o.height, TR + "coin_%s.png" % im, ["NOUS", "NOUS + pieces effacees (rose)", "VRAI 960, seconde " + im])
