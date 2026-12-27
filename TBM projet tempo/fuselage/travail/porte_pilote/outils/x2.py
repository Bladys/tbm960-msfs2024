"""blender --background --python x2.py -- fichier.blend etats=0,.15,.2 min=.01 [paires=A:B,C:D] : vraies intersections de triangles entre groupes differents (module porte_pilote contre tout), avec profondeur (vote de trois rayons)"""
import sys, os
sys.dont_write_bytecode = True; W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0, W + "/fuselage/src")
import file_attente
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import mouvement_fus as K
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); Q = dict(a.split("=", 1) for a in A[1:]); IN = .0254; MIN = float(Q.get("min", .01)); ET = [float(x) for x in Q.get("etats", "0").split(",")]; PA = [set(p.split(":")) for p in Q["paires"].split(",")] if "paires" in Q else None
P = []
for o in bpy.data.objects:
    if o.type != "MESH" or o.name.startswith("ETIQUETTE_") or "os" not in o: continue
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3)
    if len(t): P.append(dict(nom=o.name, os=o.get("os") if o.get("os") in K.GROUPES else "FUSELAGE", mod=o.get("module", ""), co=c, tri=t, lo=c.min(0), hi=c.max(0)))
DI = [Vector(v).normalized() for v in ((.3713, .7319, .5714), (-.61, .35, -.71), (.12, -.88, .45))]
def dedans(arbre, v):
    s = 0
    for di in DI:
        n = 0; o_ = Vector(v)
        while n < 40:
            h = arbre.ray_cast(o_, di)
            if h[0] is None: break
            n += 1; o_ = h[0] + di * 1e-4
        s += n % 2
    return s >= 2
for t in ET:
    M = K.etat(pilote=t); T = []
    for p in P: R = M[p["os"]]; c = p["co"] @ R[:3, :3].T + R[:3, 3]; T.append((c, c.min(0), c.max(0), None))
    arb = {}
    def arbre(i):
        if i not in arb: arb[i] = BVHTree.FromPolygons(T[i][0].tolist(), P[i]["tri"].tolist())
        return arb[i]
    for i, p in enumerate(P):
        for j in range(i + 1, len(P)):
            q = P[j]
            if p["os"] == q["os"] or "porte_pilote" not in (p["mod"], q["mod"]) or (PA and {p["nom"], q["nom"]} not in PA): continue
            if (T[i][1] > T[j][2]).any() or (T[j][1] > T[i][2]).any(): continue
            ov = arbre(i).overlap(arbre(j))
            if not ov: continue
            ta = sorted({a for a, b in ov}); tb = sorted({b for a, b in ov}); r = []
            for k, l, n in ((i, j, ta), (j, i, tb)):          # sommets des triangles en cause, dans l'autre
                s = np.unique(P[k]["tri"][n]); a = arbre(l); best = (0, None)
                for v in T[k][0][s]:
                    h = a.find_nearest(Vector(v))
                    if h[0] is not None and h[3] > best[0] and dedans(a, v): best = (h[3], v)
                r.append(best)
            w = max(r, key=lambda x: x[0]); ce = (T[i][0][P[i]["tri"][ta]].mean(1)); lo, hi = ce.min(0), ce.max(0)
            if w[0] > MIN: print("X %.2f %-22s %-22s %4d tri  prof %.3f / %.3f en (%.2f %.2f %.2f)  zone x %.1f..%.1f y %.1f..%.1f a %.1f..%.1f" % (t, p["nom"], q["nom"], len(ov), r[0][0], r[1][0], *w[1], lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
