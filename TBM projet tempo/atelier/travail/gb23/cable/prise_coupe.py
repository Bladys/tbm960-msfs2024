import sys
sys.dont_write_bytecode = True; W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [W + "commun"]
import chemin, file_attente
import bpy, numpy as np, math
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import mouv_gb23_cable as C
with bpy.data.libraries.load(W + "gb23/refs/avion.blend", link=False) as (s, d): d.objects = [n for n in s.objects if n.startswith("CTX_GPU_PRISE")]
for o in d.objects: bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update(); I = np.linalg.inv(C.fiche(1.0))
for o in d.objects:
    c = np.zeros(3 * len(o.data.vertices)); o.data.vertices.foreach_get("co", c); c = c.reshape(-1, 3); M = np.array(o.matrix_world); c = c @ M[:3, :3].T + M[:3, 3]; P = c[:, [0, 2, 1]] * [1, 1, -1] / .0254; P = P @ I[:3, :3].T + I[:3, 3]; b = BVHTree.FromPolygons(P.tolist(), [tuple(p.vertices) for p in o.data.polygons]); print(o.name, len(P), P.min(0).round(3), P.max(0).round(3))
    nl, nr = 1.493, .656; e = nl - nr
    for z in (-.05, .02, .1, .3, .5, .7, 1.0, 1.3, 1.5):
        L = []
        for a in range(0, 360, 15):
            t = math.radians(a); u = np.array([math.cos(t), math.sin(t), 0]); g = math.copysign(e, u[0]) if abs(u[0]) > 1e-6 else 0.0; p = np.array([g, 0, z]) + u * (nr - .13); h = b.ray_cast(Vector(p), Vector(u), 3.0); L.append("%d:%.3f" % (a, (h[3] - .13) if h[0] else 9))
        print("  z %.2f jeu autour du nez" % z, " ".join(L))
