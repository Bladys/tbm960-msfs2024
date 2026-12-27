import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from base import *
import pickle
G = pickle.load(open(TR + "sources.pkl", "rb")); A = pickle.load(open(TR + "absents.pkl", "rb"))["absent"]
S = ensemble(3.33, 3.33, ("CAPOT", "MOTEUR", "FUSELAGE", "TRAIN", "HELICE"))
def ajoute(noms, col=(1, .05, .8)):
    return [dict(module="ABSENT", noeud=n, mat="", V=G[n]["tri"][A[n]] * IN, UV=np.zeros((A[n].sum(), 3, 2)), im=None, fac=np.array([*col, 1.]), dec=False, trou=False, deux=True) for n in noms]
Q = [n for n in G if A[n].any() and not n.startswith(("TIRANT", "TIGE", "FERRURE_TIRANT", "GRILLE"))]; S2 = S + ajoute(Q)
for nom, o, v, t in (("g1", V(64, 14, 44), V(17, 2, 50), .42), ("g2", V(50, 6, 58), V(17, 0, 48), .36), ("d1", V(-64, 14, 44), V(-12, 3, 52), .42)):
    im, Qx, X = rend(S2, regarde(tuple(o), tuple(v), t), 1200, 860, TR + "abs_%s.png" % nom); print(nom); noms(S2, Qx, .0004)
