# vis du collet lues sur quatre photos : rayon -> coque ; et hauteur du bord de la levre au-dessus de chaque vis
from lois import *
import json
from scipy.optimize import brentq
R0 = W + "/relecture_fus/travail_arriere_contre/"; J = json.load(open(W + "/fuselage/src/photos_fus.json"))
src = open(R0 + "col2.py", encoding="utf-8").read(); i = src.index("PH={"); k = src.index("if __name__"); exec(src[i:k])
def cam(k): return json.load(open(R0 + "cam_n14.json")) if k == "n14" else J["cameras"][k]
def rayon(C, u, v):
    x, y = (u - C["w"] / 2) / C["f"], (v - C["h"] / 2) / C["f"]; a, b = x, y
    for _ in range(30): q = 1 + C["k1"] * (a * a + b * b); a, b = x / q, y / q
    d = np.array(C["R"]).T @ np.array([a, b, 1.0]); return np.array(C["pos"]), d / np.linalg.norm(d)
def coque_hit(C, u, v, s):
    o, d = rayon(C, u, v); t = np.linspace(60, 900, 3000); P = o + d * t[:, None]; ok = (P[:, 2] < -345) & (P[:, 2] > -400) & (P[:, 0] * s > 0); P, t = P[ok], t[ok]; c = E.coque(E.th_y(P[:, 1], P[:, 2]), P[:, 2])[:, 0]; g = P[:, 0] * s - c; j = np.nonzero((g[:-1] > 0) & (g[1:] <= 0))[0]
    if not len(j): return None
    j = j[0]; w = g[j] / (g[j] - g[j + 1]); return P[j] + w * (P[j + 1] - P[j])
VR = E.VIS_RACINE[[0, 5, 6, 7, 8, 9]]; VR = np.array([(19.05, -354.3), (17.8, -357.8), (17.25, -361.6), (16.98, -364.9), (16.15, -366.0)]); A = []
for k, d in PH.items():
    C = cam(k); s = d["s"]; q = [coque_hit(C, u, v, s) for u, v in d["vis"]]; q = np.array(q); A.append(q[:, 1:]); print(k, "vis (y, a) :", np.round(q[:, 1:], 2).tolist(), " ecart au modele (dy, da) :", np.round(q[:, 1:] - VR, 2).tolist())
A = np.array(A); print("moyenne des quatre avions", np.round(A.mean(0), 2).tolist()); print("ecart moyen dy, da", np.round((A - VR).mean((0, 1)), 2), "par avion", np.round((A - VR).mean(1), 2).tolist())
# hauteur du bord de levre au-dessus des vis, dans l'image, en pouces
for k, d in PH.items():
    C = cam(k); ed = np.array(d["edge"], float); o = np.argsort(ed[:, 0]); ed = ed[o]; X = E.coque(E.th_y(VR[:, 0], VR[:, 1]), VR[:, 1]) * [d["s"], 1, 1]; z = (X - np.array(C["pos"])) @ np.array(C["R"])[2]; r = [(v[1] - np.interp(v[0], ed[:, 0], ed[:, 1])) * zz / C["f"] for v, zz in zip(d["vis"], z)]; print(k, "vis sous le bord (po) :", np.round(r, 2).tolist())
