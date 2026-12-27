"""que voit-on a tel pixel d'une vue libre de voir.py (etat de repos) ? blender ... rayon_vue.py -- ens.blend cx,cy,ca dx,dy,da large taille u,v [u,v ...]"""
import sys, bpy, numpy as np
from mathutils import Matrix, Vector
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254; VB3 = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))); f3 = lambda s: Vector([float(v) for v in s.split(",")])
c, d, large, W = VB3 @ f3(A[1]) * IN, f3(A[2]), float(A[3]), int(A[4]); H = int(W * .8); z = (VB3 @ d).normalized(); x = Vector((0, 0, 1)).cross(z).normalized(); y = z.cross(x); o = c + z * large * IN * 85 / 36; dg = bpy.context.evaluated_depsgraph_get(); SC = bpy.context.scene
for q in A[5:]:
    u, v = [float(k) for k in q.split(",")]; r = (x * ((u - W / 2) / W * 36) + y * ((H / 2 - v) / W * 36) - z * 85).normalized(); p = o.copy(); L = []
    for _ in range(4):
        ok, loc, n, i, ob, m = SC.ray_cast(dg, p, r)
        if not ok: break
        h = VB3.inverted() @ loc / IN; me = ob.data; mat = me.materials[me.polygons[i].material_index].name if len(me.materials) else "-"; L.append("%s [%s] (%.2f, %.2f, %.2f)%s" % (ob.name, mat, h.x, h.y, h.z, "" if n.dot(r) < 0 else " DOS")); p = loc + r * 2e-5
    print("PIX", q, " -> ".join(L))
