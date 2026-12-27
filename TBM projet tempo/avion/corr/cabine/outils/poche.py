import sys, bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--") + 1]); lo, hi = [], []
for n in ("PP_POCHES", "PP_BRAS", "PP_BRAS_PLAQUES", "PP_POCHES_VIS"):
    o = bpy.data.objects.get(n)
    if not o: continue
    me = o.data; me.calc_loop_triangles(); v = np.empty(3 * len(me.vertices)); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3) / .0254; h = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1); t = np.empty(3 * len(me.loop_triangles), int); me.loop_triangles.foreach_get("vertices", t); t = h[t.reshape(-1, 3)]; g = (t[..., 2].max(1) > -113.6) & (t[..., 2].min(1) < -113.3) & (t[..., 0].max(1) > 22.5) & (t[..., 0].min(1) < 25.6)
    for c in sorted({round(float(y)) for y in t[g].mean(1)[:, 1]}): print(n, c, end=" ")
    if g.any(): z = t[g].reshape(-1, 3); print("\n", n, z.min(0).round(2), z.max(0).round(2)); y = z[:, 1]; b = y[y < 5]; lo.append(b.min() if len(b) else 9); hi.append(b.max() if len(b) else -9)
print("BORNES", min(lo) if lo else -6, max(hi) if hi else -2)
