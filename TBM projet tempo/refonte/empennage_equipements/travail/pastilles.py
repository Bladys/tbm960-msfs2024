"""python pastilles.py <pieces.npz> <debut du nom des vis> : pastilles de vis dont l'anneau (0,8 du demi-cote) passe sous une face voisine"""
import sys, os, math; sys.dont_write_bytecode = True; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI + "/factice")
import numpy as np; from mathutils import Vector; from mathutils.bvhtree import BVHTree
Z = np.load(sys.argv[1]); P, K = Z["P"].astype(float), Z["K"]; noms = [str(x).split("|") for x in Z["noms"]]
for i, (n, a, os_) in enumerate(noms):
    if not n.startswith(sys.argv[2]) or a != "U": continue
    g = np.array([m[2] == os_ and m[1] == "Q" for m in noms])[K]; T = P[g].reshape(-1, 3); b = BVHTree.FromPolygons([Vector(v) for v in T], [(3 * k, 3 * k + 1, 3 * k + 2) for k in range(len(T) // 3)]); q = P[K == i]; r = []
    for t in q[::2]:
        x, y = (t[1] - t[0]) / 2, (t[2] - t[1]) / 2; c = (t[0] + t[2]) / 2; m = np.cross(x, y); m /= np.linalg.norm(m); h = []
        for w in np.linspace(0, 2 * math.pi, 20, False):
            o = c + .8 * (math.cos(w) * x + math.sin(w) * y) + .12 * m; k = b.ray_cast(Vector(o), Vector(-m), .3); h.append(-9 if k[0] is None else .12 - k[3])
        r.append((max(h), sum(v > 0 for v in h), c, np.linalg.norm(x)))
    print(n, len(r), "touchees", sum(z[0] > 0 for z in r), [(round(h, 4), j, *np.round(c, 1).tolist(), round(float(l), 2)) for h, j, c, l in sorted(r, key=lambda z: -z[0])[:12] if h > 0])
