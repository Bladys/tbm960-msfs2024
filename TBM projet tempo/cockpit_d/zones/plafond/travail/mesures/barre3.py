# -*- coding: utf-8 -*-
import sys, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures")
from barre2 import *
from scipy.optimize import brentq
def sur_tole(c, z, pp, n=0.0):
    """Point (arc, s) de la tole vu au pixel z, a la hauteur n."""
    o, d = rayon(c, z, pp); f = lambda q: ((proj(c, H(q[0], q[1], n), pp)[0]) - z)
    s = least_squares(f, (0, 30)); return s.x
def dans_plan(c, z, pp, arc):
    """Point vu au pixel z, dans le plan de coupe x = constante passant par arc : rend (s, n)."""
    o, d = rayon(c, z, pp); P = H(arc, 30.0); t = (P[0] - o[0]) / d[0]; Q = o + d * t; U, S, N, P0 = B.axes(-arc, 0); q = (Q - P0) * 25.4; return q @ S, q @ np.array([0, B.n[1], B.n[2]])
if __name__ == "__main__":
    V["2643"]["pts"] = []; V["2376"]["pts"] = []
    V["2643"]["lig"] += [(18.5, None, (203, 341)), (-13.7, None, (438, 397)), (-86.8, None, (909, 473))]; V["2376"]["lig"] += [(67.7, None, (138, 169)), (53.1, None, (231, 177)), (-86.8, None, (1053, 312))]
    out = []
    for nom, d in V.items():
        d["P"] = np.zeros((0, 3)); d["Z"] = np.zeros((0, 2)); d["K"] = [(np.array([H(a, 8.0), H(a, 52.0)]) if a is not None else (HAUT if s else BAS), np.array(z, float)) for a, s, z in d["lig"]]
        s = cale(d, F0[nom]); r = residus(s.x, d); c = s.x; print(nom, "cout %.1f" % s.cost, "camera", np.round(c, 3), "uv", np.round(B.uv(c[:3]), 0)); print("   ", " ; ".join("%s %.1f" % (a, b) for a, b in zip([str(q[:2]) for q in d["lig"]], r))); out.append(c); q = lambda z, n=0.0: "%s" % np.round(sur_tole(c, z, d["pp"], n), 1)
        if nom == "2643": print("    SOURCE", q((203, 341), 2.5), "GENERATOR", q((438, 397), 2.5), "IGNITION", q((909, 473), 1.2), "fente G bas", q((18, 410)), "fente G bas creux", q((22, 398)), "haut", q((62, 178)), "fente D bas", q((598, 541)), "creux", q((604, 530)), "largeur D", q((572, 510)), q((636, 520)), "creux", q((588, 510)), q((618, 512)))
        else: print("    MAIN", q((138, 169), 1.2), "ST-BY", q((231, 177), 1.2), "IGNITION", q((1053, 312), 1.2), "fente G", q((318, 217)), q((298, 408)), "creux", q((319, 232)), q((309, 398)), "largeur", q((290, 310)), q((332, 312)), "fente D", q((797, 240)), q((786, 420)), "creux", q((797, 254)), q((790, 408)), "SOURCE", q((431, 340), 2.5), "GENERATOR", q((630, 348), 2.5))
    np.save("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures/barre_cam.npy", np.stack(out)); c1, c2 = out; p1, p2 = V["2643"]["pp"], V["2376"]["pp"]
    print("relevee : axe bout G", np.round(dans_plan(c1, (148, 133), p1, 41.5), 1), " bout D", np.round(dans_plan(c1, (728, 306), p1, -43), 1), " pivot vis bras G", np.round(dans_plan(c1, (122, 122), p1, 43), 1))
    print("   bras G : pointe haut", np.round(dans_plan(c1, (135, 92), p1, 42), 1), "bas du bras contre la fente", np.round(dans_plan(c1, (62, 290), p1, 40), 1), "bras D : haut", np.round(dans_plan(c1, (742, 285), p1, -43), 1), "bas", np.round(dans_plan(c1, (640, 445), p1, -41.6), 1))
    print("baissee : axe bout G", np.round(dans_plan(c2, (382, 285), p2, 41.5), 1), " bout D", np.round(dans_plan(c2, (888, 312), p2, -43), 1)); print("   bras G : bas", np.round(dans_plan(c2, (322, 395), p2, 40), 1), "haut", np.round(dans_plan(c2, (365, 262), p2, 42), 1), " bras D : bas", np.round(dans_plan(c2, (800, 405), p2, -41.6), 1))
