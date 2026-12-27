import bpy, sys, numpy as np
sys.dont_write_bytecode = True; A = sys.argv[sys.argv.index("--") + 1:]; sys.path.insert(0, A[1]); bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254
from mathutils import Vector; from mathutils.bvhtree import BVHTree
import pieces_capot as PC, atlas as AT
from formes import norme
R = AT.Peau(PC); V, F = [], []
for n in ("CAPOT_AV_SUP", "CAPOT_AV_INF", "PORTE_G", "PORTE_D", "BANDE_CENTRALE", "CAPOT_INF", "VIROLE_AR"):
    o = bpy.data.objects[n]; b = len(V); V += [(v.co[0] / IN, v.co[2] / IN, -v.co[1] / IN) for v in o.data.vertices]; F += [tuple(b + i for i in p.vertices) for p in o.data.polygons]
T = BVHTree.FromPolygons(V, F); o = bpy.data.objects["CAPOT_AV_INF"]; me = o.data
for q0 in ((-16.5, -5.5, -32.2), (14.9, -7, -26.9)):
    q0 = np.array(q0); best = sorted(me.polygons, key=lambda p: np.linalg.norm(np.array([p.center[0], p.center[2], -p.center[1]]) / IN - q0))[:3]
    for p in best:
        P = np.array([[me.vertices[i].co[0], me.vertices[i].co[2], -me.vertices[i].co[1]] for i in p.vertices]) / IN; c = P.mean(0); lu = [R.lit(q, R.vers(q, c)) for q in P]; n_ = Vector(norme(sum(x[4] for x in lu)))
        print("face", c.round(2), "mat", me.materials[p.material_index].name, "prof", [round(x[3], 2) for x in lu], "n_", np.array(n_).round(2), "nm", lu[0][5].round(2), "uv", [tuple(round(v, 3) for v in me.uv_layers["UVMap"].data[l].uv) for l in p.loop_indices][:1])
        for t in (.02, .35, .65, .97):
            for q in P: r = T.ray_cast(Vector(c + (q - c) * t) + n_ * .03, n_, 4.0); print("   ", t, None if r[0] is None else (np.array(r[0]).round(2), round(r[3], 2)), end="")
        print()
