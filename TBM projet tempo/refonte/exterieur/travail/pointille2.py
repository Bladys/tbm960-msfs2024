"""meme question, avec tous les niveaux de detail (l'ombre lointaine peut etre dessinee avec un autre niveau)"""
from cam import *
import glob
p = np.load(W + "cam1b.npy"); s = np.load(W + "soleil.npy"); sn = np.load(W + "sol.npy"); sol, n = sn[:3], sn[3:]
def au_sol(u, v): d = rayon(p, u, v); k = ((sol - p[:3]) @ n) / (d @ n); return p[:3] + d * k
def coupe(P, o, d):
    e1, e2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]; h = np.cross(np.broadcast_to(d, e2.shape), e2); a = (e1 * h).sum(1); ok = np.abs(a) > 1e-14; f = 1 / np.where(ok, a, 1); q = o - P[:, 0]; u = f * (q * h).sum(1); r = np.cross(q, e1); v = f * (r @ d); t = f * (e2 * r).sum(1); return np.flatnonzero(ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > .01)), t
PX = [(805, 625), (810, 618), (815, 612), (820, 608), (825, 605), (835, 607), (905, 600), (917, 603), (925, 606), (930, 603)]
for u, v in PX: g = au_sol(u, v); print((u, v), "au sol", g.round(2), "distance camera %.1f m, profondeur %.1f" % (np.linalg.norm(g - p[:3]), (g - p[:3]) @ base(p)[0]))
R = {}
for f in sorted(glob.glob(PROJET + "model/TBM960_*_LOD*.gltf")):
    nom = os.path.basename(f)[7:-5]; m = nom[:-5]; d = Modele(f); an = [a["name"] for a in d.j.get("animations", [])]; te = {k: v for k, v in (OUVERT.get(m) or {}).items() if k in an}
    for nn, (i, k), ma, X, I in d.morceaux(te or None):
        for u, v in PX:
            j, t = coupe(X[I], au_sol(u, v), s)
            if len(j): R.setdefault((u, v), []).append("%s/%s[%s] t=%s" % (nom, nn, ma.get("name"), np.unique(t[j].round(2))[:3]))
for k in PX: print(k, R.get(k))
