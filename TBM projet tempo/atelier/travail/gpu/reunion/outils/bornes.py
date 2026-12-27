# bornes (mm vrais : s, h, lat) des pieces : blender --background --python bornes.py -- <blend> [filtre] [hmax=..]
import bpy, sys, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); f = A[1] if len(A) > 1 else ""; hm = float(A[2]) if len(A) > 2 else 1e9
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type != "MESH" or f not in o.name: continue
    M = np.array(o.matrix_world); c = np.array([v.co[:] for v in o.data.vertices]) @ M[:3, :3].T + M[:3, 3]; c = np.stack([c[:, 1], c[:, 2], c[:, 0]], 1) * 1000      # Blender : x gauche, y arriere, z haut
    a, b = c.min(0), c.max(0)
    if a[1] < hm: print("%-32s s %7.0f %7.0f   h %6.0f %6.0f   lat %6.0f %6.0f   %s" % (o.name, a[0], b[0], a[1], b[1], a[2], b[2], o.get("os", "")))
