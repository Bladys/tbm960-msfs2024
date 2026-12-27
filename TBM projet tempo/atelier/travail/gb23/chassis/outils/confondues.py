# faces presque confondues (meme orientation, moins de .25 mm d'ecart) entre une piece du chassis et n'importe quelle autre piece : risque de papillotement
import sys; sys.dont_write_bytecode = True
i = sys.argv.index("--"); import bpy, numpy as np; from mathutils.bvhtree import BVHTree; from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=sys.argv[i + 1]); IN = .0254; EC = .00025; dep = {}
O = [o for o in bpy.data.objects if o.type == "MESH" and o.get("module", "") in ("chassis", "moteur", "pupitre", "carrosserie", "cable")]
for o in O:
    me = o.data; me.calc_loop_triangles(); M = o.matrix_world; V = [M @ v.co for v in me.vertices]; F = [tuple(t.vertices) for t in me.loop_triangles]; V_ = np.array(V); dep[o.name] = (V, F, BVHTree.FromPolygons(V, F), V_.min(0), V_.max(0))
R = []
for o in O:
    if o.get("module") != "chassis": continue
    V, F, _, a0, a1 = dep[o.name]; S = []
    for f in F:
        A, B, C = (V[k] for k in f); n = (B - A).cross(C - A); s = n.length / 2
        if s < 1e-7: continue
        n.normalize(); k = max(1, min(12, int((s / 1.5e-5) ** .5)))
        for u in range(k):
            for v in range(k - u): p = A + (B - A) * ((u + .33) / k) + (C - A) * ((v + .33) / k); S.append((p, n, s / (k * (k + 1) / 2)))
    for q in O:
        if q.name == o.name or (q.get("module") == "chassis" and q.name < o.name): continue
        b = dep[q.name]
        if (b[3] > a1 + EC).any() or (b[4] < a0 - EC).any(): continue
        aire, lieu, dmin = 0, None, 9
        for p, n, s in S:
            h = b[2].find_nearest(p, EC)
            if h[0] is not None and h[1].dot(n) > .985 and abs((h[0] - p).dot(n)) > (h[0] - p).length * .9 - 1e-9: aire += s; dmin = min(dmin, h[3]); lieu = lieu or p
        if aire / IN ** 2 > .02: R.append((aire / IN ** 2, o.name, q.name, dmin * 1000, tuple(round(c / IN * 25.4) for c in (lieu.x, lieu.z, -lieu.y))))
for r in sorted(R, reverse=True): print("CONFONDUES %6.2f in2  %-28s %-28s ecart mini %.3f mm  vers (x h a) %s" % r)
print("%d paires" % len(R))
