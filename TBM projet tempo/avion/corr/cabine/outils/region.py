import sys, os
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(ICI), "src", "fuselage"))
import bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
def lit(o): me = o.data; v = np.empty(3 * len(me.vertices)); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3) / .0254; return np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)
for r in A[1:]:
    b = np.array([float(x) for x in r.split(",")]).reshape(3, 2); print("REGION", r)
    for o in bpy.data.objects:
        if o.type != "MESH" or o.name.startswith("ETIQ"): continue
        v = lit(o); me = o.data; me.calc_loop_triangles(); t = np.empty(3 * len(me.loop_triangles), int); me.loop_triangles.foreach_get("vertices", t); t = v[t.reshape(-1, 3)]; g = ((t.max(1) > b[:, 0]) & (t.min(1) < b[:, 1])).all(1)
        if g.any(): z = t[g]; lo, hi = np.maximum(z.min((0, 1)), b[:, 0]), np.minimum(z.max((0, 1)), b[:, 1]); print("  %-28s %5d tri  x %6.2f %6.2f  y %6.2f %6.2f  a %7.2f %7.2f" % (o.name, g.sum(), lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]), sorted({me.materials[me.loop_triangles[i].material_index].name for i in np.nonzero(g)[0][:400]}))
for n in ("CABINE_SOUTE_CLOISON", "CABINE_SOUTE_PAROI"):
    o = bpy.data.objects.get(n)
    if o: v = lit(o); g = (v[:, 0] > 5) & (v[:, 2] < -272.5) & (v[:, 1] < 16); print(n, np.round(v[g][np.lexsort((v[g][:, 0], v[g][:, 1]))], 2).tolist())
