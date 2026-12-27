import sys
sys.dont_write_bytecode = True
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254
def lit(noms):
    VV, TT, b = [], [], 0
    for nom in noms:
        o = bpy.data.objects[nom]; me = o.data; me.calc_loop_triangles(); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3) / IN; VV.append(np.c_[V[:, 0], V[:, 2], -V[:, 1]]); TT.append(np.array([t.vertices[:] for t in me.loop_triangles]) + b); b += len(V)
    return BVHTree.FromPolygons(np.concatenate(VV).tolist(), np.concatenate(TT).tolist())
c, z = np.array([22.98, -3.89, -139.45]), np.array([.11, .75, .65]); z /= np.linalg.norm(z); x = np.cross(z, [0, 0, 1.0]); x /= np.linalg.norm(x); y = np.cross(z, x); h_, p_ = lit(["PP_HABILLAGE_GRIS"]), lit(["PP_FERRURES_PORTE", "PP_GARNITURE_BAS"])
for r in (0, .5, .92, 1.0, 1.15, 1.3, 1.45):
    L = []
    for a in np.arange(0, 360, 30 if r else 360):
        p = c + r * (np.cos(np.radians(a)) * x + np.sin(np.radians(a)) * y); q = h_.ray_cast(Vector(p + 1.0 * z), Vector(-z), 3.0); b = 1.0 - q[3]; q = p_.ray_cast(Vector(p + (b + .001) * z), Vector(z), 3.0); L.append(q[3] if q[3] is not None else np.nan)
    print("r %.2f : jeu habillage -> porte" % r, np.round(L, 3))
