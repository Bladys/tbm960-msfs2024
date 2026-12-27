import sys; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun", r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import bpy, numpy as np, cotes_aile as G, mouv_aile_gauchissement as K, pieces_aile_gauchissement as P
np.set_printoptions(precision=2, suppress=True)
bpy.ops.wm.open_mainfile(filepath=r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/gauchissement/voisins.blend")
print(sorted(o.name for o in bpy.data.objects if o.type == "MESH")[:200])
def co(n): o = bpy.data.objects[n]; c = np.zeros(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; return np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254
def ext(n, d): c = co(n); return c[np.argmax(c @ np.array(d, float))]
for n in [o.name for o in bpy.data.objects if o.name.startswith(("VOLET_", "AILE_CLOISON", "AILE_BOUCHON", "SAUMON_WINGLET", "AILERON_CORPS", "AILERON_MECHE"))]:
    c = co(n); print(n, "min", c.min(0), "max", c.max(0), "| BF ext", ext(n, (1, 0, -3)), "BF int", ext(n, (-1, 0, -3)), "haut", ext(n, (0, 1, 0)))
print("BOUCHON", G.BOUCHON, "y", float(G.y_haut(G.BOUCHON["x"], G.BOUCHON["a"]))); print("ouverture spoiler", np.array(G.ouverture_spoiler()))
for x in (200.9, 240.0): print("levre H", x, float(G.AILERON_H(x)), float(G.y_haut(x, G.AILERON_H(x))), "bf", float(G.a_bf(x)), float(G.y_haut(x, G.a_bf(x))))
