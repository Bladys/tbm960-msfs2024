import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src")
from projette import *
np.set_printoptions(precision=1, suppress=True, linewidth=190)
c0 = np.array([-101.15, 112.9, 25.65]); n0 = np.array([-.04, .28, -.96]); n0 /= np.linalg.norm(n0); e1 = np.array([1., 0, 0]); e1 -= (e1 @ n0) * n0; e1 /= np.linalg.norm(e1); e2 = np.cross(e1, n0); e2 *= np.sign(e2[1])
def montre(nom, k, px, sx=-1):
    r = rel("N", k, sx, px); X = r[:, 2:5] * [sx, 1, 1]; w = X - c0 * [1 if sx < 0 else -1, 1, 1]; u, v, h = w @ e1, w @ e2, w @ n0; print(nom, "\n u", u, "\n v", v, "\n h", h, "\n t", r[:, 0], "\n angle", r[:, 1])
montre("bord de la cuvette CHECK", -1, [(152,165),(153,185),(158,205),(167,225),(185,243),(165,141),(190,131),(215,130),(240,141),(255,165)])
montre("creux du pouce, bord", -1, [(112,245),(118,270),(125,300),(128,330),(140,355),(160,362),(200,335),(240,295),(262,250)])
o, d = rayon("N", [[600,300]]); print("camera N, repere local reel", o)
o, d = rayon("V", [[600,300]]); print("camera V, repere local reel", o)
print("origine du repere local dans H", pose(np.zeros((1,3)), 1, 0., 0., F["pente"], F["yt"]), "pente deg", np.degrees(F["pente"]))
print("roulis deg", {k: round(np.degrees(v),1) for k,v in F["roulis"].items()}, "recul", {k: round(v,2) for k,v in F["recul"].items()})
