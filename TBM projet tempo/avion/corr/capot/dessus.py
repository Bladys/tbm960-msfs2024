# la tole polie et les vis restent-elles au-dessus de la peau ? rayon depuis 0,3 po au-dessus de chaque triangle visible
import sys, numpy as np
from mathutils import Vector; from mathutils.bvhtree import BVHTree
D = sys.argv[sys.argv.index("--") + 1]
for k in ("avant", "apres"):
    d = np.load(D + "/k_%s.npz" % k); p, o, noms, m = d["p"].astype(float), d["o"], d["noms"], d["m"]; V = p.reshape(-1, 3); F = np.arange(len(V)).reshape(-1, 3)
    T = BVHTree.FromPolygons(V.tolist(), F.tolist(), epsilon=0.0); f = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); ar = np.linalg.norm(f, axis=1) / 2; f /= np.maximum(2 * ar, 1e-12)[:, None]; c = p.mean(1)
    for nom, q in (("COL_PRISE", (noms[o] == "COL_PRISE")), ("VIS du capot", np.char.startswith(noms[o].astype(str), "VIS_"))):
        I = np.nonzero(q & (ar > 1e-6))[0]; ko = 0.0; tot = 0.0; ex = []
        for i in I:
            r = T.ray_cast(Vector(c[i] + f[i] * .30), Vector(-f[i]), .30 - .0005)
            tot += ar[i]
            if r[0] is not None and not noms[o[r[2]]].startswith(("VIS_", "COL_PRISE", "LEVRE")): ko += ar[i]; ex.append((round(.30 - r[3], 3), str(noms[o[r[2]]]), str(m[i]), c[i].round(1).tolist()))
        # une face tournee vers la peau (dessous) est normalement recouverte : on ne compte que celles qui regardent dehors
        ex.sort(key=lambda e: -e[0]); fin = [e for e in ex if e[0] < .08]; print(k, nom, "triangles", len(I), "aire %.1f, sous une autre surface %.2f po2 (%d), dont a moins de .08 : %d" % (tot, ko, len(ex), len(fin)), fin[:6])
