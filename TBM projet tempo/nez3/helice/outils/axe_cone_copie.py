"""Direction de l'axe d'helice dans le repere du faisceau : silhouettes du cone d'helice relevees sur les photos (surface de revolution connue)."""
import sys, os, numpy as np
from PIL import Image
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/final/src"); sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/pointage")
import cotes as C
from faisceau import Probleme, TAILLE, Rot, arm
from scipy.optimize import least_squares
Z = np.load("faisceau.npz", allow_pickle=True); CAM = {str(k): Z["C"][i] for i, k in enumerate(Z["photos"])}
# colonnes x -> (haut, bas) approches, affines ensuite sur le gradient
APPROX = dict(
 oeemh={775: (1609, 1645), 790: (1595, 1660), 800: (1586, 1668), 820: (1573, 1684), 840: (1562, 1692), 860: (1556, 1700), 880: (1547, 1706)},
 fhahf554={270: (1099, 1129), 285: (1090.5, 1137), 300: (1083, 1145), 320: (1073.4, 1155.2), 340: (1065, 1164.5)},
 n330kt={280: (2222, 2289), 320: (2198, 2312), 400: (2158, 2351), 500: (2110, 2391), 560: (2086, 2409), 620: (2065, 2425), 680: (2050, 2439)},
 n961pg={5670: (1993, 2041), 5640: (1973, 2055), 5600: (1953, 2071), 5560: (1937, 2087), 5520: (1922, 2101), 5480: (1909, 2114), 5440: (1899, 2126)})
def affine(im, x, y, h=6):
    c = im[max(0, int(y) - h - 3):int(y) + h + 4, int(x) - 1:int(x) + 2].mean(1); g = np.abs(np.convolve(c, [1, 1, 0, -1, -1], "same")); g[:3] = 0; g[-3:] = 0
    g = g * np.exp(-((np.arange(len(g)) + max(0, int(y) - h - 3) - y) / 5.0) ** 2); i = int(g.argmax()); w = g[max(0, i - 1):i + 2]; k = np.arange(max(0, i - 1), i + 2)
    return max(0, int(y) - h - 3) + (w * k).sum() / w.sum()
OBS = {}
for k, T in APPROX.items():
    im = np.asarray(Image.open("photos/%s.jpg" % k).convert("RGB"), float).mean(2) if os.path.exists("photos/%s.jpg" % k) else np.asarray(Image.open([f"photos/{f}" for f in os.listdir("photos") if f.startswith(k)][0]).convert("RGB"), float).mean(2)
    OBS[k] = [(x, affine(im, x, h), affine(im, x, b)) for x, (h, b) in T.items()]
    print(k, " ".join("%d:%.1f/%.1f" % o for o in OBS[k]), " milieux", " ".join("%.1f" % ((o[1] + o[2]) / 2) for o in OBS[k]))
pr = Probleme.proj
def silhouette(cam, W, tip, th, ps, f=1.0):
    """points de la surface du cone ou la normale est perpendiculaire au rayon visuel, projetes."""
    ax = np.array([np.sin(ps) * np.cos(th), np.sin(th), np.cos(ps) * np.cos(th)])      # vers l'avant
    u = np.cross([0, 1.0, 0], ax); u /= np.linalg.norm(u); v = np.cross(ax, u)
    a = np.linspace(.02, C.L_CONE - .2, 160); r = C.rayon_cone(C.A_CONE_AV - a) * f; dr = np.gradient(r, a)
    P = []; e = cam[4:7]
    for sgn in (1, -1):
        for ai, ri, di in zip(a, r, dr):                                        # n = radial cos - ... : n.(e - p) = 0
            c0 = tip - ax * ai; w = e - c0; A = w @ u; B = w @ v; K = -(w @ ax) * di + ri      # normale = radial + di*ax ; (radial + di ax).(w - ri radial) = 0
            m = np.hypot(A, B); q = (ri - di * (w @ ax)) / m
            if abs(q) > 1: continue
            t = np.arctan2(B, A) + sgn * np.arccos(q); P.append((sgn, *(c0 + ri * (np.cos(t) * u + np.sin(t) * v))))
    P = np.array(P); uv, _ = pr(None, cam, P[:, 1:], W); return P[:, 0], uv
def residus(v, ks, sep=False):
    E = []
    for i, k in enumerate(ks):
        cam = CAM[k]; W = TAILLE[k]; th, ps = v[0], v[1]; tip = np.array([0, 0, 21.95]) + 0; dx, dy = v[3 + 2 * i:5 + 2 * i]
        s, uv = silhouette(cam, W, tip, th, ps, v[2]); uv = uv + [dx, dy]; ymoy = uv[:, 1].mean(); e = []
        for x, h, b in OBS[k]:
            for cible, sg in ((h, 0), (b, 1)):
                c = []
                for g in (1, -1):
                    m = s == g; xs, ys = uv[m, 0], uv[m, 1]; o = np.argsort(xs)
                    if xs.min() <= x <= xs.max(): c.append(np.interp(x, xs[o], ys[o]))
                if len(c) == 2: e.append((min(c) if sg == 0 else max(c)) - cible)
                else: e.append(0.0)
        E.append(np.array(e) / (TAILLE[k][0] / 3840))
    return E if sep else np.concatenate(E + [v[3:] / 6])
for ks in [[k] for k in OBS] + [list(OBS)]:
    r = least_squares(residus, np.r_[0, 0, 1, np.zeros(2 * len(ks))], args=(ks,), x_scale=np.r_[.01, .01, .02, np.ones(2 * len(ks))], loss="soft_l1", f_scale=1.5)
    J = r.jac; cov = np.linalg.pinv(J.T @ J); print("%-40s tangage %.2f deg (+ = nez haut) +- %.2f   lacet %.2f +- %.2f   rayon x %.3f   eqm %s px   decalage pointe %s" % (",".join(ks), np.degrees(r.x[0]), np.degrees(np.sqrt(cov[0, 0])), np.degrees(r.x[1]), np.degrees(np.sqrt(cov[1, 1])), r.x[2], " ".join("%.2f" % np.sqrt((e ** 2).mean()) for e in residus(r.x, ks, True)), np.round(r.x[3:], 1)))
