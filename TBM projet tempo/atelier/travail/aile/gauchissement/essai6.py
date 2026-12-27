import sys; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun", r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import bpy, numpy as np, cotes_aile as G, mouv_aile_gauchissement as K
np.set_printoptions(precision=1, suppress=True)
bpy.ops.wm.open_mainfile(filepath=r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/gauchissement/voisins.blend")
def tri(n):
    o = bpy.data.objects[n]; c = np.zeros(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254
    o.data.calc_loop_triangles(); t = np.zeros(len(o.data.loop_triangles) * 3, int); o.data.loop_triangles.foreach_get("vertices", t); return c[t.reshape(-1, 3)]
def coupe(T, v):      # segments de la coupe par le plan v = cte, dans le repere de la commande (u, z)
    Q = K.vers_cmd(T.reshape(-1, 3)).reshape(-1, 3, 3); S = []
    for q in Q:
        d = q[:, 1] - v
        if d.min() > 0 or d.max() < 0: continue
        p = [q[i] + (q[j] - q[i]) * d[i] / (d[i] - d[j]) for i, j in ((0, 1), (1, 2), (2, 0)) if d[i] * d[j] < 0]
        if len(p) == 2: S.append((p[0][0], p[0][2], p[1][0], p[1][2]))
    return np.array(S)
for n in ("MVOLET_CHAPES", "MVOLET_RAIL_E"):
    T = tri(n); T = T[(T[:, :, 0].min(1) > 192)]
    for v in (-46, -40, -34, -28, -24, -18, 0):
        S = coupe(T, v)
        if len(S): u = S[:, [0, 2]]; z = S[:, [1, 3]]; print(n, "v", v, ": u %.0f..%.0f z %.0f..%.0f ; z max par tranche de u :" % (u.min(), u.max(), z.min(), z.max()), [(int(a), round(float(z[(u >= a) & (u < a + 6)].max()), 0)) for a in range(int(u.min()), int(u.max()) + 1, 6) if ((u >= a) & (u < a + 6)).any()])
