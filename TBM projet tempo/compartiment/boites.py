import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); IN = .0254; F = a[1].split(",") if len(a) > 1 else None
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type != "MESH" or not len(o.data.vertices) or (F and not any(o.name.startswith(f) for f in F)): continue
    v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); M = np.array(o.matrix_world); v = (v @ M[:3, :3].T + M[:3, 3]) / IN; x, y, s = v[:, 0], v[:, 2], -3.85 + v[:, 1] * 1.0
    print("%-26s x %7.2f %7.2f   y %7.2f %7.2f   s %7.2f %7.2f   %7d tri" % (o.name, x.min(), x.max(), y.min(), y.max(), s.min(), s.max(), sum(len(p.vertices) - 2 for p in o.data.polygons)))
