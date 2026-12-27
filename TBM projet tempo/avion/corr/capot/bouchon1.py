# geometrie autour du bouchon d'huile dans moteur1.blend
import bpy, sys, numpy as np
sys.path.insert(0, sys.argv[-1]); A = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254
def P(o):
    m = o.data; c = np.empty(len(m.vertices) * 3); m.vertices.foreach_get("co", c); c = c.reshape(-1, 3); c = c @ np.array(o.matrix_world)[:3, :3].T + np.array(o.matrix_world)[:3, 3]; return np.c_[c[:, 0], c[:, 2], -c[:, 1]] / IN
b = bpy.data.objects["BOUCHON_HUILE"]; m = b.data; print("fin", [x.name for x in m.materials]); Q = P(b)
for k, x in enumerate(m.materials):
    v = sorted({i for p in m.polygons if p.material_index == k for i in p.vertices}); q = Q[v]; print(x.name, len(v), "min", q.min(0).round(2), "max", q.max(0).round(2))
box = (np.array([-2, 2, -76.]), np.array([27, 20, -40.]))
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type != "MESH" or not len(o.data.vertices): continue
    q = P(o); k = ((q > box[0]) & (q < box[1])).all(1)
    if k.any() and o["groupe"] != "MOTEUR" or o.name in ("BOUCHON_HUILE", "RESERVOIR_HUILE"): print("%-24s %-9s tout [%s] [%s]  dedans [%s] [%s]" % (o.name, o["groupe"], q.min(0).round(1), q.max(0).round(1), q[k].min(0).round(1), q[k].max(0).round(1)))
c = P(bpy.data.objects["CAISSON_ISOLE"]); print("caisson", c.min(0), c.max(0)); h = c[c[:, 1] > c[:, 1].max() - 1.5]; print("dessus", h.min(0), h.max(0), len(h))
