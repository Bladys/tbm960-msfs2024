"""rayons tirés depuis la caméra du dessous autour des deux points clairs : où passent-ils, entre quelles pièces ?"""
import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import chemin, file_attente, bpy, numpy as np
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1]); sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); mm = lambda v: (round(v[1] * 1000, 1), round(v[2] * 1000, 1), round(v[0] * 1000, 1))      # s, h, lat
for o in bpy.data.objects:
    if o.name.startswith(("CABLE_SOUPLE", "CABLE_DEROULE", "FICHE_")): o.hide_viewport = True
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); T = {}
for s in np.arange(1880, 2060, 1.5):                                            # verticale : trous vus droit du dessous
    for l in np.arange(300, 425, 1.0):
        ok, p, n, i, o, m = sc.ray_cast(dg, Vector((l / 1000, s / 1000, -.2)), Vector((0, 0, 1)))
        if not ok: T.setdefault(round(s, 1), []).append(l)
print("TROUS verticaux :", {k: (min(v), max(v), len(v)) for k, v in list(T.items())[:: max(1, len(T) // 14)]} or "aucun")
V = []
for a in np.arange(-.45, .46, .05):                                             # un peu en biais, comme la perspective
    for b in np.arange(-.30, .31, .05):
        d = Vector((a, b, 1)).normalized()
        for s in np.arange(1930, 2060, 4):
            for l in np.arange(345, 385, 2):
                P = Vector((l / 1000, s / 1000, .592)); q = P - d * .9; ok, p, n, i, o, m = sc.ray_cast(dg, q, d)
                if not ok: V.append((s, l, round(a, 2), round(b, 2)))
V = np.array(V)
if len(V): print("TROUS biais : %d rayons libres au niveau h 592 ; s %.0f a %.0f, lat %.0f a %.0f ; direction a %.2f a %.2f, b %.2f a %.2f" % (len(V), V[:, 0].min(), V[:, 0].max(), V[:, 1].min(), V[:, 1].max(), V[:, 2].min(), V[:, 2].max(), V[:, 3].min(), V[:, 3].max()))
else: print("TROUS biais : aucun")
if len(V): 
    for q in V[:: max(1, len(V) // 12)]: print("TROUS  s %.0f lat %.0f  dlat/dh %.2f ds/dh %.2f" % tuple(q))
