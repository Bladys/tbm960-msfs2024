# sens des faces de la platine de ventilateur : aire projetee vers l'exterieur, par orientation, et ce que voit un rayon venant du dehors
import bpy, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
for n, sg in (("INT_VENTIL_PLATINE_G", 1), ("INT_VENTIL_PLATINE_D", -1)):
    o = bpy.data.objects[n]; me = o.data; b = BVHTree.FromPolygons([v.co[:] for v in me.vertices], [p.vertices[:] for p in me.polygons]); av = ar = rien = 0; c = np.array([v.co[:] for v in me.vertices]); lo, hi = c.min(0), c.max(0)
    for y in np.linspace(lo[1], hi[1], 40):
        for z in np.linspace(lo[2], hi[2], 40):
            h = b.ray_cast(Vector((sg * 2.0, y, z)), Vector((-sg, 0, 0)))
            if h[0] is None: rien += 1
            elif h[1].x * sg > 0: av += 1
            else: ar += 1
    print("PLATINE", n, "faces tournees vers le dehors %d, vers le dedans %d, rien %d" % (av, ar, rien), "bornes", np.round(lo, 3), np.round(hi, 3))
