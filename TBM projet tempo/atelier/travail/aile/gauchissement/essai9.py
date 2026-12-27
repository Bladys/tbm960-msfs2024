import sys; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun", r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import bpy, numpy as np, cotes_aile as G, mouv_aile_gauchissement as K
np.set_printoptions(precision=1, suppress=True)
bpy.ops.wm.open_mainfile(filepath=r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/gauchissement/voisins.blend")
def co(n): o = bpy.data.objects[n]; c = np.zeros(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; return np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254
for n, x0, x1 in (("MVOLET_FERRURES", 146.5, 151), ("MVOLET_VERIN_E", 193, 200), ("MVOLET_VERIN_E", 185, 193), ("MVOLET_VERIN_E", 170, 185)):
    c = co(n); c = c[(c[:, 0] > x0) & (c[:, 0] < x1)]
    if not len(c): print(n, x0, x1, "rien"); continue
    q = K.vers_cmd(c); print(n, "x %.1f..%.1f" % (c[:, 0].min(), c[:, 0].max()), "u %.0f..%.0f v %.0f..%.0f z %.0f..%.0f" % (q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max(), q[:, 2].min(), q[:, 2].max()), bpy.data.objects[n].get("libelle", ""), bpy.data.objects[n].get("os"))
    for v0 in range(-90, 70, 20):
        k = (q[:, 1] >= v0) & (q[:, 1] < v0 + 20)
        if k.any(): print("    v %d..%d : u %.0f..%.0f z %.0f..%.0f" % (v0, v0 + 20, q[k, 0].min(), q[k, 0].max(), q[k, 2].min(), q[k, 2].max()))
c = co("MVOLET_VERIN_E"); q = K.vers_cmd(c); k = (q[:, 0] < 1112) & (q[:, 2] < 60)
print("MVOLET_VERIN_E partie gauche", k.sum(), "sommets")
for u0 in range(1050, 1112, 6):
    j = k & (q[:, 0] >= u0) & (q[:, 0] < u0 + 6)
    if j.any(): print("    v u %d..%d : v %.0f..%.0f z %.0f..%.0f (%d)" % (u0, u0 + 6, q[j, 1].min(), q[j, 1].max(), q[j, 2].min(), q[j, 2].max(), j.sum()))
