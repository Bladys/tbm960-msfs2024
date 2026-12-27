# -*- coding: utf-8 -*-
"""Platines : cercles 3D cales sur cinq photos, avec les poses du second faisceau. mm, repere local du volant gauche."""
import sys, json; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src")
from faisceau2 import *
from platines import cercle3, ecart_contour
F2 = json.load(open(V + "travail/faisceau2.json")); CN, CV = np.array(F2["camN"]), np.array(F2["camV"])
def vers(p_mm, im, k, mir=True):
    p = np.atleast_2d(p_mm) * ([k, 1, 1] if mir else [1, 1, 1])
    if im in "NV": return proj(p, CN if im == "N" else CV, 1151 if im == "N" else 1146, 647 if im == "N" else 644)
    c = "%s%+d" % (im, k); return pH(im, pose(p / 25.4, k, F2["roulis"][c], F2["recul"][c], F2["pente"], F2["yt"]))
if __name__ == "__main__":
    out = {}
    for nom, d in PLAT.items():
        c0 = np.array(F2["points"][nom + "_p"]) * 25.4; q = {c: (px(c, v),) + tuple(O[c][:2]) + (dict(D=1.2, E=2.5, A=1.5)[O[c][0]] * (3 if c == "Dge" else 1),) for c, v in d.items()}; q["N"] = (PLN[nom], "N", -1, .6)
        if nom in PLV: q["V"] = (PLV[nom], "V", 1, .7)
        nrm = lambda x: np.array([np.sin(x[4]), np.sin(x[3]) * np.cos(x[4]), -np.cos(x[3]) * np.cos(x[4])])
        def f(x):
            C3 = cercle3(x[:3], nrm(x), x[5]); return np.r_[np.concatenate([np.arctan(ecart_contour(v, vers(C3, im, k)) / s / 3) * 3 for v, im, k, s in q.values()]), (x[:3] - c0) / 3]
        b = min((least_squares(f, np.r_[c0, np.radians(t0), 0, 11], x_scale=[1, 1, 1, .1, .1, 1]) for t0 in (10, 40)), key=lambda s: s.cost); x = b.x; J = b.jac; sd = np.sqrt(np.diag(np.linalg.pinv(J.T @ J)) * max(1, 2 * b.cost / (len(b.fun) - 6))); n = nrm(x); tip = np.array(F2["points"][nom + "_b"]) * 25.4; h = (tip - x[:3]) @ n; v12 = np.array(F2["points"][nom + "_v1"]) - np.array(F2["points"][nom + "_v2"])
        print("%-5s centre %s ; montee %.1f +/- %.1f deg, exterieur %.1f +/- %.1f ; diametre %.2f +/- %.2f ; bouton a %.1f, decale %s ; entraxe des vis %.1f ; cout %.1f" % (nom, x[:3].round(1), np.degrees(x[3]), np.degrees(sd[3]), np.degrees(x[4]), np.degrees(sd[4]), 2 * x[5], 2 * sd[5], h, (tip - x[:3] - h * n).round(1), np.linalg.norm(v12) * 25.4, b.cost)); out[nom] = dict(c=x[:3].tolist(), n=n.tolist(), d=float(2 * x[5]), h=float(h), vis=float(np.linalg.norm(v12) * 25.4))
    json.dump(out, open(V + "travail/platines2.json", "w"), indent=0)
    # petits diametres sur la vue N (tres nette) : bouton, collerette ; echelle locale au centre de la platine
    ech = {n: np.linalg.norm(vers(np.array(out[n]["c"]) + [5, 0, 0], "N", -1) - vers(np.array(out[n]["c"]) - [5, 0, 0], "N", -1)) / 10 for n in out}; print("echelle N px/mm", {k: round(v, 2) for k, v in ech.items()})
