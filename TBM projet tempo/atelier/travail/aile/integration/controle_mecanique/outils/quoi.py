import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import collections
A = sys.argv[sys.argv.index("--") + 1:]; P = lit(A[0], A[1], avion=os.path.join(chemin.DOSSIER, "references", "avion.blend"))
for l in open(A[2], encoding="utf8"):
    c = [z.strip() for z in l.split("|")] + [""] * 6
    if len(c[0]) < 2: continue
    pose(P, **K.lit(c[4])); T, I, L, V, F = reunit(P); N, _ = normales(V, F); ce, di = ([float(x) for x in c[k].split(",")] for k in (1, 2)); large = float(c[3]); W = 200; foc = 85
    z = Vector(di).normalized(); x = Vector((0, 1, 0)).cross(z); x = x.normalized() if x.length > 1e-4 else Vector((1, 0, 0)); y = z.cross(x); C = Vector(ce) + z * large * foc / 36; q = collections.Counter()
    for py in range(150):
        for px in range(W):
            u, w = (px + .5) / W - .5, (py + .5) / W - .375; d = (x * u * 36 / foc - y * w * 36 / foc - z).normalized(); h, nn, i, s = T.ray_cast(C, d)
            q["CIEL" if h is None else P[I[i]]["nom"] + ("" if Vector(N[i]).dot(d) < 0 else "(dos)") + ":" + str(P[I[i]]["fin"][P[I[i]]["mat"][L[i]]] if P[I[i]]["os"] != "(avion)" else "")] += 1
    print(c[0], {k: v for k, v in q.most_common(12)}, flush=True)
