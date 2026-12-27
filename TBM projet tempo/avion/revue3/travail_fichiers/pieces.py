import bpy, sys, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); z = np.load(A[1]); L = []
for o in bpy.data.objects:
    if o.type != "MESH" or not len(o.data.polygons): continue
    n = np.empty(len(o.data.polygons), np.int32); o.data.polygons.foreach_get("loop_total", n); a = np.empty(len(n)); o.data.polygons.foreach_get("area", a); v = z[o.name] if o.name in z.files else np.ones(len(n), bool)
    if o.get("atlas") in "VLEI": v = np.ones(len(n), bool)
    L.append((int((n[v] - 2).sum()), o.name, o.get("atlas"), o.get("os"), a[v].sum() / .0254 ** 2, int((n - 2).sum()), o.get("niv", 0)))
for t in sorted(L, reverse=True)[:60]: print("PIECE %6d vus sur %6d  %-28s %s %-20s %8.0f po2 niv %s" % (t[0], t[5], t[1], t[2], t[3], t[4], t[6]))
print("TOTAL", sum(t[0] for t in L))
