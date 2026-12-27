# liste.py <fichier.blend> : objets, triangles, groupe, encombrement dans le repere T
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
bpy.ops.wm.open_mainfile(filepath=a[0]); import cotes_train as K
Mi = np.linalg.inv(np.array(K.T2H)); tot = 0
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type != "MESH" or not o.name.startswith("BAS"): continue
    m = o.data; m.calc_loop_triangles(); n = len(m.loop_triangles); tot += n; V = np.array([(o.matrix_world @ v.co)[:] for v in m.vertices]); k = 39.3700787 if "-m" in a else 1
    P = (np.c_[V * k, np.ones(len(V))] @ Mi.T)[:, :3]
    print("L %-22s %6d  X %6.2f %6.2f  Y %6.2f %6.2f  Z %6.2f %6.2f  %s" % (o.name, n, P[:, 0].min(), P[:, 0].max(), P[:, 1].min(), P[:, 1].max(), P[:, 2].min(), P[:, 2].max(), "cache" if o.hide_render else ""), dict(o.items()).get("os", ""))
print("L total", tot)
