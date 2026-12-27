# profil x(y) de pieces voisines a quelques a : blender --background --python bornes.py -- fichier NOM,NOM a,a
import sys, bpy, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import file_attente
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
for n in A[1].split(","):
    o = bpy.data.objects.get(n)
    if o is None: print("BORNE absent", n); continue
    me = o.data; me.calc_loop_triangles(); M = np.array(o.matrix_world); c = np.zeros(3 * len(me.vertices)); me.vertices.foreach_get("co", c); c = (c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]) / .0254; H = np.c_[c[:, 0], c[:, 2], -c[:, 1]]
    print("BORNE %s x %.2f %.2f y %.2f %.2f a %.2f %.2f mat %s" % (n, H[:, 0].min(), H[:, 0].max(), H[:, 1].min(), H[:, 1].max(), H[:, 2].min(), H[:, 2].max(), [m.name for m in me.materials]))
    t = np.zeros(3 * len(me.loop_triangles), int); me.loop_triangles.foreach_get("vertices", t); T = H[t.reshape(-1, 3)]
    for a in map(float, A[2].split(",")):
        s = set()
        for q in T:
            d = q[:, 2] - a
            if d.min() < 0 < d.max():
                for i in range(3):
                    j = (i + 1) % 3
                    if d[i] * d[j] < 0: k = d[i] / (d[i] - d[j]); p = q[i] + k * (q[j] - q[i]); s.add((round(float(p[0]), 2), round(float(p[1]), 2)))
        s = sorted(p for p in s if p[0] > 14); print("   a %.1f :" % a, s[:26])
