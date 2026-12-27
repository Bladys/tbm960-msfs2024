"""quelles pieces rencontre un rayon : bl rayon.py ENSEMBLE x,y,a dx,dy,da [x,y,a dx,dy,da ...]"""
import bpy, sys
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); dg = bpy.context.evaluated_depsgraph_get(); I = .0254
def B(p): return Vector((p[0], -p[2], p[1]))
for o, d in zip(A[1::2], A[2::2]):
    o = B([float(v) for v in o.split(",")]) * I; d = B([float(v) for v in d.split(",")]).normalized(); print("RAYON", [round(v, 3) for v in o]); t = 0
    for _ in range(8):
        ok, p, n, i, ob, M = bpy.context.scene.ray_cast(dg, o, d)
        if not ok: break
        t += (p - o).length; m = ob.evaluated_get(dg).data; f = m.polygons[i]; mat = ob.material_slots[f.material_index].name if ob.material_slots else "-"
        print("   TOUCHE x=%.3f y=%.3f a=%.3f  %-28s %-18s normale %s" % (p.x / I, p.z / I, -p.y / I, ob.name, mat, [round(v, 2) for v in (n.x, n.z, -n.y)])); o = p + d * 1e-5
