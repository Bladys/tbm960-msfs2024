"""rollPID conseille, effet des ailerons change par l'epaisseur d'aile et les spoilers (mesure R4 du 25/12 : x0,83 a 147 kt, x0,88 a 93 kt), puis compense par aileron_effectiveness 1.15"""
from choix import CAS, entre
import boucle as B, inspect
from boucle import *
print(inspect.signature(B.vol_r)); k = [p for p in inspect.signature(B.vol_r).parameters if p in ("k", "ka", "kt", "kr", "eff", "gain")]; print("facteur d'effet :", k)
if k:
    for n, rr in (("conseille", (2, .5, 1)), ("doux", (1.5, .2, 1)), ("ferme", (3, 1, 1))):
        for e in (.83, .95, 1.0, 1.05, 1.15):
            print("%-10s effet x%.2f " % (n, e), " | ".join("%s " % nom + " ".join("%4.1fs +%.1f" % (entre(R, o, 1), max(0, (np.sign(o - p0) * (R[:, 2] - o)).max())) for v, a in CAS for R in [vol_r(rr, o, 40, v, a, ph0=p0, besoin=b, **{k[0]: e})]) for nom, o, p0, b in (("0>25", 25., 0., 0.), ("36>25", 25., 36., -.026), ("-25>25", 25., -25., 0.))))
