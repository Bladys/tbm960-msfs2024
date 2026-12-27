import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from base import *
S = ensemble(3.33, 0.0)
for s in S:
    if "TIGE_G" in s["noeud"] or "TIRANT_G" in s["noeud"]:
        v = s["V"].reshape(-1, 3); print(s["noeud"], len(s["V"]), v.min(0).round(4), v.max(0).round(4))
b = V(20.65, 10.60, 65.6); print("bouche du tube (m)", b.round(4))
vues = {
    "a_devant_dehors": ((.16, .05, .30), (0, 0, 0), .32),
    "b_de_cote": ((.42, .04, .0), (0, 0, 0), .24),
    "c_dessus": ((.10, .35, .12), (0, 0, 0), .30),
    "d_axe_du_tube": ((.0, .03, .42), (0, 0, 0), .20),
    "e_dessous": ((.25, -.28, .12), (0, 0, 0), .30),
}
for n, (o, v, t) in vues.items():
    im, Q, X = rend(S, regarde(tuple(b + np.array(o)), tuple(b + np.array(v)), t), 900, 700, TR + "pied1_%s.png" % n, soleil=(.6, .7, .3)); print("--", n); noms(S, Q, .01)
