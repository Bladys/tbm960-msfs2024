# coins dont la normale ponderee s'ecarte de plus de 70 degres de leur face, dans tous les modules ; puis faces de la quille presque confondues avec la peau
import sys, os, math; sys.dont_write_bytecode = True
B = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr/queue/"; sys.path.insert(0, B + "src/fuselage")
import bpy, numpy as np, atlas as AT
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; MODS = A[0].split(","); IN = .0254; tot = [0, 0]; SC = bpy.context.scene; garde = {}
for m in MODS:
    f = B + ("avant/modules/mod_%s.blend" % m[1:] if m[0] == "-" else "travail/modules/mod_%s.blend" % m)
    with bpy.data.libraries.load(f, link=False) as (s, d): d.objects = list(s.objects)
    L = []; nc = nb = 0
    for o in d.objects:
        if o is None or o.type != "MESH": continue
        SC.collection.objects.link(o)
        if o.name.startswith(("QUEUE_QUILLE_G", "PEAU_AR", "PEAU_MI_V")): garde[o.name] = o
        if not len(o.data.polygons) or o.get("normales") == "champ" or "decor" in o: continue
        bpy.context.view_layer.update(); k_ = AT.normales_ponderees(o); me = o.data; print('   securite', o.name, k_) if k_ else None; n = np.zeros(3 * len(me.loops)); me.corner_normals.foreach_get("vector", n); n = n.reshape(-1, 3); fn = np.zeros(3 * len(me.polygons)); me.polygons.foreach_get("normal", fn); fn = fn.reshape(-1, 3); tt = np.zeros(len(me.polygons), int); me.polygons.foreach_get("loop_total", tt); ar = np.zeros(len(me.polygons)); me.polygons.foreach_get("area", ar); ar = ar / IN ** 2; fl = np.repeat(np.arange(len(tt)), tt); c = (n * fn[fl]).sum(1); b = c < math.cos(math.radians(70)); nc += len(b); nb += int(b.sum())
        if b.any(): F = np.unique(fl[b]); L.append((float(ar[F].sum()), o.name, int(b.sum()), len(b), len(F), float(ar[F].max())))
        if o.name.startswith(("QUEUE_QUILLE_G", "PEAU_AR_V", "PEAU_AR_G", "PEAU_MI_V")): garde[o.name] = o
    print("MODULE %-13s coins %7d  ecart > 70 deg : %5d (%.3f %%)" % (m, nc, nb, 100 * nb / max(nc, 1))); tot[0] += nc; tot[1] += nb
    for a, n_, k, t, q, mx in sorted(L, reverse=True)[:7]: print("     %-28s %4d coins / %6d, %4d faces, aire %.3f po2 (la plus grande %.3f)" % (n_, k, t, q, a, mx))
print("TOTAL", tot)
def H(o):
    c = np.zeros(3 * len(o.data.vertices)); o.data.vertices.foreach_get("co", c); c = c.reshape(-1, 3) / IN; return np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1)
if "QUEUE_QUILLE_G" in garde and any(k.startswith("PEAU") for k in garde):
    P = [(k, H(o), [tuple(p.vertices) for p in o.data.polygons]) for k, o in garde.items() if k.startswith("PEAU")]; T = [(k, BVHTree.FromPolygons(v.tolist(), f)) for k, v, f in P]; q = garde["QUEUE_QUILLE_G"]; v = H(q); q.data.calc_loop_triangles(); R = []
    for t in q.data.loop_triangles:
        a, b, c = v[list(t.vertices)]; n = np.cross(b - a, c - a); s = np.linalg.norm(n)
        if s < 1e-6: continue
        n /= s
        for u, w in ((1 / 3, 1 / 3), (.1, .1), (.8, .1), (.1, .8), (.45, .45), (.45, .1), (.1, .45)):
            p = a + (b - a) * u + (c - a) * w
            for k, tr in T:
                h = tr.find_nearest(Vector(p), .1)
                if h[0] is None: continue
                if abs(np.dot(n, h[1])) > .95: R.append((float(np.dot(p - np.array(h[0]), np.array(h[1]))), *p, s / 2, float(np.dot(n, h[1]))))
    R = np.array(R); print("QUILLE : points paralleles a la peau a moins de .1 po :", len(R))
    for lo, hi in ((-.1, -.06), (-.06, -.045), (-.045, -.02), (-.02, -.005), (-.005, -.001), (-.001, .001), (.001, .005), (.005, .02), (.02, .1)):
        m = (R[:, 0] >= lo) & (R[:, 0] < hi); print("   ecart %.3f..%.3f : %4d points" % (lo, hi, m.sum()), "a %.0f..%.0f y %.1f..%.1f  sens moyen %.2f" % (R[m, 3].min(), R[m, 3].max(), R[m, 2].min(), R[m, 2].max(), R[m, 5].mean()) if m.any() else "")
