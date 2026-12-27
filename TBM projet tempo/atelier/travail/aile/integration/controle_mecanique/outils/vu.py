# un croisement se voit-il de dehors ? milieu de chaque segment d'intersection, decale de .01 du cote des deux faces avant, rayons vers le dehors
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
from mathutils.geometry import intersect_ray_tri
A = sys.argv[sys.argv.index("--") + 1:]; COTE = A[1]; PAIRES = [q.split("+") for q in A[2].split(",")]; ETATS = A[3].split("/") if len(A) > 3 else [""]
P = lit(A[0], COTE, avion=os.path.join(chemin.DOSSIER, "references", "avion.blend"))
n = 400; k = np.arange(n) + .5; ph = np.arccos(1 - 2 * k / n); th = np.pi * (1 + 5 ** .5) * k; DIR = np.stack([np.cos(th) * np.sin(ph), np.cos(ph), np.sin(th) * np.sin(ph)], 1)
def seg(T1, T2):
    pts = []
    for X, Y in ((T1, T2), (T2, T1)):
        for i in range(3):
            o, d = Vector(X[i]), Vector(X[(i + 1) % 3]) - Vector(X[i]); L = d.length
            if L < 1e-9: continue
            h = intersect_ray_tri(Vector(Y[0]), Vector(Y[1]), Vector(Y[2]), d / L, o, True)
            if h is not None and (h - o).dot(d) >= -1e-9 and (h - o).length <= L + 1e-9: pts.append(np.array(h))
    if len(pts) < 2: return None
    return pts[0], pts[-1]
for et in ETATS:
    pose(P, **K.lit(et)); T, I, L, V, F = reunit(P); N_ = {p["nom"]: p for p in P}
    for a, b in PAIRES:
        if a not in N_ or b not in N_: print(et or "repos", a, b, "absent"); continue
        p, q = N_[a], N_[b]; o = arbre(p).overlap(arbre(q)); np_, _ = normales(p["c"], p["tri"]); nq, _ = normales(q["c"], q["tri"]); res = []; lon = 0
        for i, j in o:
            s = seg(p["c"][p["tri"][i]], q["c"][q["tri"][j]])
            if s is None: continue
            l = float(np.linalg.norm(s[0] - s[1])); lon += l
            if l < .004: continue
            m = (s[0] + s[1]) / 2; w = np_[i] + nq[j]
            if np.linalg.norm(w) < .2: continue
            w = w / np.linalg.norm(w); x = m + .012 * w; c = 0; best = None
            for d in DIR:
                if d @ np_[i] <= .05 or d @ nq[j] <= .05: continue
                h = T.ray_cast(Vector(x), Vector(d), 400)[0]
                if h is None: c += 1; best = d if best is None else best
            if c: res.append((c / n, l, m.round(2).tolist(), best.round(2).tolist()))
        vis = sum(r[1] for r in res); res.sort(key=lambda r: -r[0]); print("%-10s %s x %s : %d couples, trace %.2f in, visible du dehors %.2f in ; %s" % (et or "repos", a, b, len(o), lon, vis, res[:3]), flush=True)
