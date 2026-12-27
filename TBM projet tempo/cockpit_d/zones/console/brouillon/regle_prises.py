import sys, time, pickle; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/console/outils")
import numpy as np, prises as Q
from heurts import *
O = Q.ORI; o1 = O["CON_001"]; o5 = O["CON_005"]; RAY = pickle.load(open(ICI_ + "brouillon/rayons.pkl", "rb"))
print({(c, on): [(r[2], len(r[6])) for r in RAY if r[0] == c and r[1] == on] for c in ("CON_003", "CON_004") for on in ("pilote", "droite", "pres, vers le milieu")})
FIX = ("fixe", np.array((-82, 46, -3104.)), np.array((-48, 60, -3044.)))
def eval_(lev, tg, ad, vol=((-11, 112, -10), (11, 156, 3)), ga=((-19, 121, -35), (19, 146, -4))):
    """lev : liste de paves de la manette, tous donnes depuis l'origine de la manette, sauf les volets"""
    R = {}
    for c, on, st, M1, M5, o, d in RAY:
        D = {"CON_001": np.min([Q.entre(M1, np.array(a, float) + o1, np.array(b, float) + o1, o, d) for a, b in lev], axis=0), "CON_003": Q.entre(M1, np.array(tg[0], float) + o1, np.array(tg[1], float) + o1, o, d), "CON_004": Q.entre(M1, np.array(ad[0], float) + o1, np.array(ad[1], float) + o1, o, d), "CON_002": Q.entre(M1, np.array(ga[0], float) + o1, np.array(ga[1], float) + o1, o, d),
             "CON_005": np.minimum(Q.entre(M5, np.array(vol[0], float) + o5, np.array(vol[1], float) + o5, o, d), Q.entre(np.eye(4), FIX[1], FIX[2], o, d))}
        k = list(D); A = np.stack([D[q] for q in k]); i = A.argmin(0); f = np.isfinite(A.min(0)); R[c, on, st] = (len(d), {q: float(((i == a) & f).mean()) for a, q in enumerate(k)}, float((~f).mean()))
    return R
def resume(R, seuil=.97):
    for c in ("CON_001", "CON_003", "CON_004", "CON_005"):
        L = [(k, v) for k, v in R.items() if k[0] == c]; w = np.array([v[0] for _, v in L], float); b = np.array([v[1][c] for _, v in L]); print("  %s : juste %.3f en moyenne, pire %.2f ;" % (c, (w * b).sum() / w.sum(), b.min()), [(k[1], k[2], v[0], round(v[1][c], 2), {q: round(x, 2) for q, x in v[1].items() if x > .01 and q != c}) for k, v in L if v[1][c] < seuil][:6] if c != "CON_001" else "rien sous la souris %.2f" % ((w * np.array([v[2] for _, v in L])).sum() / w.sum()))
if __name__ == "__main__":
    for nom, a in {"depart": ([((-46, 150, -66), (28, 184, -41))], ((26, 154, -37), (35.5, 172, -18)), ((-28, 176, -25), (-5, 190.5, -5))), "plus large": ([((-46, 150, -68), (25, 185, -26))], ((26, 154, -37), (35.5, 172, -18)), ((-28, 180, -25), (-5, 190.5, -5))), "deux": ([((-46, 152, -66), (25, 186, -26)), ((-30, 144, -72), (20, 180, -40))], ((26, 154, -37), (35.5, 172, -18)), ((-28, 176, -25), (-5, 190.5, -5)))}.items(): print(nom); resume(eval_(*a))
