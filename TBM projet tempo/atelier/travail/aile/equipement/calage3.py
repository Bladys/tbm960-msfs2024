# -*- coding: utf-8 -*-
"""Calage generique : points connus, lignes connues (distance d'un pixel a la courbe projetee), silhouette du radome. Une photo = un dictionnaire dans PH."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from trc import *
from calage import rv, regard
from scipy.optimize import least_squares
np.set_printoptions(precision=2, suppress=True, linewidth=190)
PIQUE = 0.0
def radome(y0=-4.45, pique=PIQUE, R=5.93, joint=-129.4, roulis=-7.5, x0=178.0):
    t = math.radians(pique); u = np.array([0, -math.sin(t), math.cos(t)]); ex = np.array([1.0, 0, 0]); ey = np.cross(u, ex); o = np.array([x0, y0, joint]); r = math.radians(roulis); return o, u, ex * math.cos(r) - ey * math.sin(r) * -1 if False else ex * math.cos(r) - ey * math.sin(r), ey * math.cos(r) + ex * math.sin(r), R
def surf_radome(o, u, ex, ey, R, n=40, m=90):
    s = np.r_[np.linspace(0, 5, 8), 5 + 11.1 * np.sin(np.linspace(0, np.pi / 2, n))]; r = np.r_[np.full(8, R), R * np.cos(np.linspace(0, np.pi / 2, n))]; t = np.linspace(0, 2 * np.pi, m, endpoint=False); return (o + s[:, None, None] * u + r[:, None, None] * (np.cos(t)[None, :, None] * ex + np.sin(t)[None, :, None] * ey))
def ba(x): x = np.asarray(x, float); a = G.a_ba(x); y = np.array([G.y_haut(np.array([xx]), np.array([aa - 1e-3]))[0] for xx, aa in zip(x, a)]); return np.stack([x, y, a], 1)
def seg(q, C):
    A, B = C[:-1], C[1:]; D = B - A; t = np.clip(((q - A) * D).sum(1) / np.maximum((D * D).sum(1), 1e-9), 0, 1); return np.linalg.norm(q - (A + t[:, None] * D), axis=1).min()
def distl(U, C): return np.array([seg(q, C) for q in np.asarray(U, float)])
PH = {
 "n850": dict(w=1800, h=1200, f0=30000, pos0=(210, -120, -60), vers=(180, -5, -132), haut=(0, 0, 1),
   lignes=[("boudin bas ext", lambda: G.peau(np.linspace(185.5, 215, 12), G.BOUDIN_B(np.linspace(185.5, 215, 12)), "b"), [(1010, 487), (1200, 380), (1400, 266), (1600, 151), (1790, 42)]),
           ("boudin bas int", lambda: G.peau(np.linspace(140, 171, 12), G.BOUDIN_B(np.linspace(140, 171, 12)), "b"), [(5, 1050), (170, 955), (340, 860), (510, 762)])],
   sil=[("aile ext", 1, np.linspace(185.5, 215, 10), [(1080, 305), (1300, 182), (1500, 68), (1600, 12)]), ("aile int", 1, np.linspace(140, 171, 10), [(10, 885), (150, 812), (300, 732), (370, 697)])],
   radome=[(140, 330), (160, 250), (200, 205), (260, 175), (340, 160), (430, 160), (540, 185), (640, 230), (740, 285), (820, 335), (150, 400), (185, 480), (245, 555), (320, 620), (420, 690), (500, 738)],
   joint=[(872, 450), (862, 530), (835, 600), (800, 655), (755, 710), (700, 753), (650, 773)], points=[]),
}
def modele(p, d, R0, tout=False):
    cam = dict(R=rv(p[:3]) @ R0, pos=p[3:6], f=d["f0"] * math.exp(p[6]), cx=d["w"] / 2, cy=d["h"] / 2); e = []; nom = []
    for n, C, U in d["_l"]: e.append(distl(U, proj(cam, C))); nom.append(n)
    for n, L, U in d["_s"]:                                   # silhouette du bord d'attaque : enveloppe des sections
        q = proj(cam, L.reshape(-1, 3)).reshape(L.shape[:2] + (2,)); U = np.asarray(U, float); w = d["dir"]; r = []
        for u in U:
            # position du bord le plus en avant (suivant la normale image w) au droit du point
            t = np.array([np.interp(u @ np.array([-w[1], w[0]]), *(lambda s, v: (s[np.argsort(s)], v[np.argsort(s)]))(q[:, j] @ np.array([-w[1], w[0]]), q[:, j] @ np.array(w))) for j in range(q.shape[1])]); r.append(t.max() - u @ np.array(w))
        e.append(np.array(r)); nom.append(n)
    o, u, ex, ey, R = radome(p[7], p[8]); S = surf_radome(o, u, ex, ey, R); q = proj(cam, S.reshape(-1, 3)); ce = proj(cam, (o + u * 7)[None])[0]; w_ = q - ce; an = np.arctan2(w_[:, 1], w_[:, 0]); ra = np.linalg.norm(w_, axis=1); r = []
    for z in np.asarray(d["radome"], float):
        w = z - ce; m = np.abs((an - math.atan2(w[1], w[0]) + np.pi) % (2 * np.pi) - np.pi) < .05; r.append(np.linalg.norm(w) - ra[m].max())
    e.append(np.array(r)); nom.append("radome"); C = proj(cam, np.r_[S[0], S[0][:1]]); e.append(distl(d["joint"], C)); nom.append("joint")
    for n, X, U in d["points"]: e.append((proj(cam, np.array([X]))[0] - U)); nom.append(n)
    if tout: return cam, e, nom
    return np.concatenate(e + [np.array([p[6] * 2, (p[7] + 4.45) * 20, (p[8] - PIQUE) * 2])])
def cale(n, vues=None):
    d = PH[n]; d["_l"] = [(a, f(), u) for a, f, u in d["lignes"]]; D = np.r_[0, .1, .25, .5, .8, 1.2, 1.8, 2.6]
    d["_s"] = [(a, np.stack([np.concatenate([G.peau(X, G.a_ba(X) - k - 1e-3, "b") for k in D] + [G.peau(X, G.a_ba(X) - k - 1e-3, "h") for k in D]).reshape(-1, len(X), 3)], 0)[0].transpose(1, 0, 2), u) for a, _, X, u in d["sil"]]
    best = None
    for dp in ((0, 0, 0), (40, 0, 0), (-40, 0, 0), (0, 0, 60), (0, 0, -40), (30, 0, 60)):
        pos0 = np.array(d["pos0"], float) + dp; R0 = regard(pos0, np.array(d["vers"], float), d["haut"]); q = proj(dict(R=R0, pos=pos0, f=1.0, cx=0, cy=0), np.array([[178, -4.5, -129.4], [178, -4.5, -113.3]])); f = np.linalg.norm(np.array(d.get("nez", d["radome"][0]), float) - np.array(d["joint"][0], float)) / max(np.linalg.norm(q[0] - q[1]), 1e-6); d["f0"] = f
        s = least_squares(modele, np.r_[0, 0, 0, pos0, 0, -4.45, PIQUE], args=(d, R0), x_scale=np.r_[.05, .05, .05, 20, 20, 20, .2, .3, 2], loss="soft_l1", f_scale=4.0, max_nfev=300)
        if best is None or s.cost < best[0]: best = (s.cost, s.x, R0, f)
    c, x, R0, d["f0"] = best; cam, e, nom = modele(x, d, R0, True); print("==", n, "cout %.0f" % c)
    for a, b in zip(nom, e): print("  %-16s rms %5.1f" % (a, math.sqrt(np.mean(b ** 2))), b.round(1).tolist())
    print("   pos", cam["pos"], "f %.0f" % cam["f"], "y axe %.2f pique %.2f" % (x[7], x[8]), "echelle %.1f px/in" % (cam["f"] / ((np.array([178, -4.5, -129.4]) - cam["pos"]) @ cam["R"][2])))
    C = json.load(open(ICI + "/cams.json")); C[n] = dict(R=cam["R"].tolist(), pos=list(cam["pos"]), f=cam["f"], cx=cam["cx"], cy=cam["cy"], w=d["w"], h=d["h"], local=d.get("image", "ref/%s_pod.jpg" % n)); json.dump(C, open(ICI + "/cams.json", "w"), indent=1)
if __name__ == "__main__":
    PH["n850"]["dir"] = (-.485, -.875)
    for n in sys.argv[1:]: cale(n)
