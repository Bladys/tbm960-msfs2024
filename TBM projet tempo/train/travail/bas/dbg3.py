import sys, bpy, numpy as np
from mathutils import Vector; from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--") + 1]); IN = .0254
B = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/"; sys.path[:0] = [B + "src"]
import cotes_train as K
I = np.linalg.inv(np.array(K.T2H))
def lis(n):
    o = bpy.data.objects[n]; me = o.data; W = np.array(o.matrix_world); V = np.array([v.co for v in me.vertices]) @ W[:3, :3].T + W[:3, 3]; V = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1) / IN; V = V @ I[:3, :3].T + I[:3, 3]; me.calc_loop_triangles(); T = np.array([list(t.vertices) for t in me.loop_triangles])
    E = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); u, c = np.unique(E[:, 0] * (len(V) + 1) + E[:, 1], return_counts=True); return V, T, BVHTree.FromPolygons(V.tolist(), T.tolist()), int((c != 2).sum())
e = lis("BAS_ECROU_ESSIEU"); m = lis("ROUE_MARQUES_EXT")
print("ARETES OUVERTES ecrou", e[3], "marques", m[3]); print("BOITE ecrou", e[0].min(0).round(3), e[0].max(0).round(3)); print("BOITE marques", m[0].min(0).round(3), m[0].max(0).round(3))
print("TRIANGLES QUI SE CROISENT", len(e[2].overlap(m[2]))); print("DISTANCE MIN marques -> ecrou %.3f" % min(e[2].find_nearest(Vector(v))[3] for v in m[0]), " ecrou -> marques %.3f" % min(m[2].find_nearest(Vector(v))[3] for v in e[0]))
for n in sorted(o.name for o in bpy.data.objects if o.name.startswith("ROUE_") and o.type == "MESH"):
    r = lis(n); k = e[2].overlap(r[2]); print("ROUE", n, "ouvertes", r[3], "croisements avec l'ecrou", len(k))
