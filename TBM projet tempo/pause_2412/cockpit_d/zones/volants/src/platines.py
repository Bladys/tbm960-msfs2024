# -*- coding: utf-8 -*-
"""Chaque platine = cercle 3D (centre, normale, rayon) cale sur ses contours dans toutes les photos, poses du faisceau fixees. Unites mm, repere local du volant gauche."""
import sys, json; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src")
from faisceau_volant import *
F = json.load(open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/travail/faisceau_volant.json"))
def vers_photo(p_mm, im, k, mir=True):
    p = np.atleast_2d(p_mm) / 25.4 * ([k, 1, 1] if mir else [1, 1, 1]); c = "%s%+d" % (im, k); return pH(im, pose(p, k, F["roulis"][c], F["recul"][c], F["pente"], F["yt"]))
def cercle3(c, n, r, m=72):
    n = n / np.linalg.norm(n); u = np.cross(n, [1, 0, 0]); u /= np.linalg.norm(u); v = np.cross(n, u); t = np.linspace(0, 2 * np.pi, m, endpoint=False)[:, None]; return c + r * (np.cos(t) * u + np.sin(t) * v)
def ecart_contour(q, poly):
    """distance signee des points q au polygone projete"""
    d = np.linalg.norm(q[:, None] - poly[None], axis=2); j = d.argmin(1); n = len(poly); a, b = poly[(j - 1) % n], poly[(j + 1) % n]; t = b - a; t /= np.linalg.norm(t, axis=1)[:, None]; w = q - poly[j]; return w[:, 0] * t[:, 1] - w[:, 1] * t[:, 0]
if __name__ == "__main__":
    out = {}
    for nom, d in PLAT.items():
        c0 = np.array(F["points"][nom + "_p"]) * 25.4; q = {c: px(c, v) for c, v in d.items()}
        def f(x):
            n = np.array([np.sin(x[4]), np.sin(x[3]) * np.cos(x[4]), -np.cos(x[3]) * np.cos(x[4])]); C3 = cercle3(x[:3], n, x[5]); r = []
            for c, v in q.items():
                im, k = O[c][:2]; e = ecart_contour(v, vers_photo(C3, im, k)); r.append(np.arctan(e / dict(D=1.2, E=2.5, A=1.5)[im] / 3) * 3)
            return np.r_[np.concatenate(r), (x[:3] - c0) / 4]
        b = None
        for t0 in (20, 40, 60):
            s = least_squares(f, np.r_[c0, np.radians(t0), 0, 12], x_scale=[1, 1, 1, .1, .1, 1])
            if b is None or s.cost < b.cost: b = s
        J = b.jac; sd = np.sqrt(np.diag(np.linalg.pinv(J.T @ J)) * max(1, 2 * b.cost / (len(b.fun) - 6))); x = b.x; tip = np.array(F["points"][nom + "_b"]) * 25.4; n = np.array([np.sin(x[4]), np.sin(x[3]) * np.cos(x[4]), -np.cos(x[3]) * np.cos(x[4])]); h = (tip - x[:3]) @ n; lat = tip - x[:3] - h * n
        print("%-5s centre %s +/- %s ; normale : montee %.1f +/- %.1f deg, vers l'exterieur %.1f +/- %.1f ; diametre %.1f +/- %.1f mm ; bout du bouton a %.1f mm (decale de %s) ; cout %.1f" % (nom, x[:3].round(1), sd[:3].round(1), np.degrees(x[3]), np.degrees(sd[3]), np.degrees(x[4]), np.degrees(sd[4]), 2 * x[5], 2 * sd[5], h, lat.round(1), b.cost)); out[nom] = dict(c=x[:3].tolist(), n=n.tolist(), d=float(2 * x[5]), h=float(h))
    json.dump(out, open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/travail/platines.json", "w"), indent=0)
