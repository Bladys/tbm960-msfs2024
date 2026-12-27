import sys, os
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(ICI), "src", "fuselage"))
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
import mouvement_fus as K
A = sys.argv[sys.argv.index("--") + 1:]; F = [a for a in A if "=" not in a]; Q = dict(a.split("=", 1) for a in A if "=" in a); MIENS = Q["pieces"].split(","); ETATS = Q.get("etats", ";").split(";"); R = []
for f in F:
    bpy.ops.wm.open_mainfile(filepath=f); O = {}; r = {}
    for o in bpy.data.objects:
        if o.type != "MESH" or "os" not in o or o.name.startswith("ETIQ"): continue
        me = o.data; me.calc_loop_triangles(); v = np.empty(3 * len(me.vertices)); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3) / .0254; t = np.empty(3 * len(me.loop_triangles), int); me.loop_triangles.foreach_get("vertices", t); O[o.name] = (np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1), t.reshape(-1, 3), o["os"])
    for e in ETATS:
        M = K.etat(**K.lit(e)); W = {}
        for n, (v, t, g) in O.items(): h = v @ M[g][:3, :3].T + M[g][:3, 3]; W[n] = (h, h.min(0), h.max(0), t)
        arb = {}
        def arbre(n):
            if n not in arb: arb[n] = BVHTree.FromPolygons(W[n][0].tolist(), W[n][3].tolist())
            return arb[n]
        for n in [x for x in O if x.startswith(tuple(MIENS))]:
            for m in O:
                if m == n or (e and O[m][2] == O[n][2]): continue
                if (W[n][1] > W[m][2]).any() or (W[m][1] > W[n][2]).any(): continue
                c = arbre(n).overlap(arbre(m))
                if c: i = np.unique([x for x, _ in c]); z = W[n][0][W[n][3][i]].mean(1); r[(e, n, m)] = (len(c), z.min(0), z.max(0))
    R.append(r)
a, b = R
for k in sorted(b, key=lambda k: (k[0], k[1], k[2])):
    na = a[k][0] if k in a else 0
    if b[k][0] > na * 1.35 + 3: print("%-12s %-24s x %-28s %4d -> %4d  x %6.1f %6.1f  y %6.1f %6.1f  a %7.1f %7.1f" % (k[0] or "ferme", k[1][:24], k[2][:28], na, b[k][0], b[k][1][0], b[k][2][0], b[k][1][1], b[k][2][1], b[k][1][2], b[k][2][2]))
print("fini")
