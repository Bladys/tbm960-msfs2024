"""quel objet se trouve entre le soleil et la tache pointillee ?"""
from cam import *
p = np.load(W + "cam1b.npy"); s = np.load(W + "soleil.npy"); sn = np.load(W + "sol.npy"); sol, n = sn[:3], sn[3:]
import glob
def au_sol(u, v): d = rayon(p, u, v); k = ((sol - p[:3]) @ n) / (d @ n); return p[:3] + d * k
for u, v in ((815, 612), (805, 625), (825, 605), (835, 607), (917, 606), (925, 608)): print((u, v), "au sol", au_sol(u, v).round(3))
def coupe(P, o, d):
    """triangles coupes par la demi-droite o + t d"""
    e1, e2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]; h = np.cross(np.broadcast_to(d, e2.shape), e2); a = (e1 * h).sum(1); ok = np.abs(a) > 1e-14; f = 1 / np.where(ok, a, 1); q = o - P[:, 0]; u = f * (q * h).sum(1); r = np.cross(q, e1); v = f * (r @ d); t = f * (e2 * r).sum(1); return np.flatnonzero(ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > .01)), t
mods = sorted({os.path.basename(f)[7:-10] for f in glob.glob(PROJET + "model/TBM960_*_LOD0.gltf")})
TT = dict(OUVERT)
for m in mods:
    d = Modele(PROJET + "model/TBM960_%s_LOD0.gltf" % m)
    for nn, (i, k), ma, X, I in d.morceaux(TT.get(m) or None):
        P_ = X[I]
        for u, v in ((815, 612), (805, 625), (825, 605), (835, 607), (917, 606), (925, 608)):
            j, t = coupe(P_, au_sol(u, v), s)
            if len(j): print((u, v), m, nn, ma.get("name"), ma.get("alphaMode"), "t", np.unique(t[j].round(2))[:4], json_ext(ma) if False else list(ma.get("extensions", {}).keys()))
