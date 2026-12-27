# triangles par objet et volume range, etat ferme : blender --background --python compte.py -- escalier.blend
import sys, bpy, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import file_attente, cotes_fuselage as F
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--") + 1]); V = {}; tot = 0
for o in sorted((o for o in bpy.context.scene.objects if o.type == "MESH" and "os" in o), key=lambda o: o.name):
    me = o.data; me.calc_loop_triangles(); M = np.array(o.matrix_world); c = np.zeros(3 * len(me.vertices)); me.vertices.foreach_get("co", c); c = (c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]) / .0254; H = np.c_[c[:, 0], c[:, 2], -c[:, 1]]
    n = len(me.loop_triangles); tot += n; print("OBJ %-24s %-15s %s %5d  x %6.2f %6.2f  y %6.2f %6.2f  a %7.2f %7.2f | %s" % (o.name, o["os"], o["atlas"], n, H[:, 0].min(), H[:, 0].max(), H[:, 1].min(), H[:, 1].max(), H[:, 2].min(), H[:, 2].max(), o["libelle"]))
    V.setdefault("ESC" if o["os"].startswith("ESC") else "RAMPE" if o["os"].startswith("RAMPE") else "MP" if o["os"].startswith("MP") else "FIXE", []).append(H)
    if o["os"].startswith("ESC"):
        d = np.array([F.x_escalier(y, a) for _, y, a in H]) - H[:, 0]
        if d.min() < 0: i = int(d.argmin()); print("     depasse F.x_escalier de %.2f en (%.2f %.2f %.2f)" % (-d.min(), *H[i]))
for k, L in V.items():
    H = np.concatenate(L); print("VOLUME %-6s x %.2f %.2f  y %.2f %.2f  a %.2f %.2f" % (k, H[:, 0].min(), H[:, 0].max(), H[:, 1].min(), H[:, 1].max(), H[:, 2].min(), H[:, 2].max()))
print("TOTAL", tot)
