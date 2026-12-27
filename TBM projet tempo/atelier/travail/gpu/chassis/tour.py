"""tour complet de chaque roue : intersections vraies de triangles avec toutes les pièces fixes du chariot, et jeu le plus petit autour des pièces d'essieu"""
import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import chemin, famille as FA, file_attente, bpy, numpy as np
from mathutils.bvhtree import BVHTree
import cotes_gpu as G, mouv_gpu_chassis as MV
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1])
def lis(o):
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); return np.stack([c[:, 1], c[:, 2], c[:, 0]], 1) * 1000, t.reshape(-1, 3)      # s, h, lat (mm)
FIXE = {}
for o in bpy.data.objects:
    if o.type == "MESH" and not o.name.startswith(("ROUE_", "ETIQUETTE_", "CABLE_SOUPLE", "CABLE_DEROULE", "FICHE")) and len(o.data.polygons): c, t = lis(o); FIXE[o.name] = (c, BVHTree.FromPolygons(c.tolist(), t.tolist()))
print("TOUR", len(FIXE), "pieces fixes")
for r, R, s in (("AV_G", G.ROUE_AV, MV.R_AV), ("AV_D", G.ROUE_AV, MV.R_AV), ("AR_G", G.ROUE_AR, MV.R_AR), ("AR_D", G.ROUE_AR, MV.R_AR)):
    W = [(o.name, *lis(o)) for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("ROUE_" + r)]; C = np.array([R["s"], s, 0.0]); mal = {}; pres = {}
    for k in range(48):
        a = np.radians(7.5 * k); M = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
        for n, c, t in W:
            q = (c - C) @ M.T + C; A = BVHTree.FromPolygons(q.tolist(), t.tolist()); lo, hi = q.min(0) - 30, q.max(0) + 30
            for f, (cf, B) in FIXE.items():
                if (cf.max(0) < lo).any() or (cf.min(0) > hi).any(): continue
                x = A.overlap(B)
                if x: mal[(n, f)] = max(mal.get((n, f), 0), len(x))
                if k % 12 == 0:
                    z = cf[((cf > lo) & (cf < hi)).all(1)]
                    if len(z): d = min(A.find_nearest(p.tolist())[3] for p in z); pres[f] = min(pres.get(f, 1e9), d)
    print("TOUR roue", r, "intersections :", mal or "aucune", "| plus proches (mm) :", ", ".join("%s %.1f" % (f, d) for f, d in sorted(pres.items(), key=lambda u: u[1])[:7]))
