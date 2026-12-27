import sys; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun", r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import bpy, numpy as np, math, cotes_aile as G, mouv_aile_gauchissement as K, pieces_aile_gauchissement as P, mouvement as MV
from mathutils.bvhtree import BVHTree
from mathutils import Vector
np.set_printoptions(precision=2, suppress=True)
bpy.ops.wm.open_mainfile(filepath=r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/gauchissement/voisins.blend")
def geo(n):
    o = bpy.data.objects[n]; c = np.zeros(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254
    return c, [tuple(p.vertices) for p in o.data.polygons]
def arbre(n, M=None): c, f = geo(n); c = G.applique(M, c) if M is not None else c; return BVHTree.FromPolygons([tuple(q) for q in c], f), c
# support exterieur : dessous de peau et de doublure au droit du tambour, dans le repere du tambour (mm)
print("tambour ext : dessus (peau, doublure, semelle) et dessous, en v (mm) dans MD, par z arriere")
T = {n: arbre(n)[0] for n in ("AILE_EXTRADOS", "AILE_DOUBLURE_HAUTE", "AILE_LONGERON_SEMELLES", "AILE_INTRADOS", "AILE_DOUBLURE_BASSE") if n in bpy.data.objects}
for u in (-12, 0, 12):
    for z in (3, 6, 12, 18, 25, 32, 36, 40):
        o = G.applique(P.MD, np.array([u, 0, -z]) * P.MM); d = P.MD[:3, 1]; s = []
        for n in ("AILE_EXTRADOS", "AILE_DOUBLURE_HAUTE", "AILE_LONGERON_SEMELLES"): h = T[n].ray_cast(Vector(o), Vector(d)) if n in T else (None,) * 4; s.append("%.1f" % (h[3] * 25.4) if h[0] is not None else "-")
        for n in ("AILE_INTRADOS", "AILE_DOUBLURE_BASSE", "AILE_LONGERON_SEMELLES"): h = T[n].ray_cast(Vector(o), Vector(-d)) if n in T else (None,) * 4; s.append("%.1f" % (-h[3] * 25.4) if h[0] is not None else "-")
        print("  u %4d z %3d :" % (u, z), " ".join("%7s" % q for q in s))
# profondeur des croisements restants : sommets de A de l'autre cote de B (distance a la surface, mm)
import re
def etat(**k): return {"aileron": 0, "tab": 0, "volet": 0, **k}
print([n for n in dir(MV) if not n.startswith("_")][:40])
