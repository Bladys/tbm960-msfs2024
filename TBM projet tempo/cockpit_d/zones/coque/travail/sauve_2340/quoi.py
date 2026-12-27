# -*- coding: utf-8 -*-
"""quoi.py ox,oy,oa vx,vy,va g px,py ... : pieces rencontrees par le rayon d'un pixel d'une vignette de loupe.py (760 x 520)"""
import sys; from jours import *
def pieces(cle="b"):
    with np.load("nappes.npz") as z: d = {k: z[k] for k in z.files}
    I = json.loads(bytes(d["info"]).decode()); o = []
    for k, n in enumerate(I):
        if "%d_%s_v" % (k, cle) in d and n["noeud"] != "COQ_ARRIERE_PROVISOIRE": q = d["%d_%s_q" % (k, cle)]; o.append((n["noeud"] + "/" + n["ile"], d["%d_%s_v" % (k, cle)], np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])))
    if os.path.exists("voisins.npz"):
        z = np.load("voisins.npz")
        for k in z.files:
            if k.endswith("|v"): t = z[k[:-1] + "t"]; o.append(("VOISIN " + k[:-2], z[k], t if t.shape[1] == 3 else np.concatenate([t[:, [0, 1, 2]], t[:, [0, 2, 3]]])))
    return o + [("EXT " + e[3], e[0], e[1]) for e in exterieur()]
def touches(P, o, d):
    r = []
    for n, v, t in P:
        a, e1, e2 = v[t[:, 0]], v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]; p = np.cross(d, e2); det = (e1 * p).sum(1); det = np.where(np.abs(det) < 1e-12, 1e-12, det); s = o - a; u = (s * p).sum(1) / det; q = np.cross(s, e1); w = (q @ d) / det; x = (e2 * q).sum(1) / det; ok = (u >= 0) & (w >= 0) & (u + w <= 1) & (x > .01)
        if ok.any(): i = np.where(ok, x, 1e9).argmin(); r.append((round(float(x[i]), 2), n, (o + d * x[i]).round(2).tolist(), bool(np.cross(e1[i], e2[i]) @ d < 0)))
    return sorted(r)[:4]
def rayon_pixel(o, v, g, px, py, L=760, H=520):
    K = camera(o, v, g).astype(float); a, r = K[3:6], K[6:9]; u = np.cross(r, a); d = a + r * (2 * px / L - 1) * g * L / H + u * (1 - 2 * py / H) * g; return d / np.linalg.norm(d)
if __name__ == "__main__":
    A = sys.argv[1:]; L, H = (1500, 950) if "grand" in A else (760, 520); A = [a for a in A if a != "grand"]; o = np.array([float(x) for x in A[0].split(",")]); v = np.array([float(x) for x in A[1].split(",")]); g = float(A[2]); P = pieces()
    for a in A[3:]: px, py = [float(x) for x in a.split(",")]; print(a, *touches(P, o, rayon_pixel(o, v, g, px, py, L, H)), sep="\n    ")
