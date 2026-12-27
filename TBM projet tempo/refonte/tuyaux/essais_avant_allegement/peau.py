# epaisseur libre entre un point du compartiment et la porte fermee : lancer de rayon vers l'exterieur (x) dans le fichier du moteur
import bpy, sys, json
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[-3:]
bpy.ops.wm.open_mainfile(filepath=A[-2]); P = json.load(open(A[-1])); I = .0254; dg = bpy.context.evaluated_depsgraph_get()
noms = [o for o in bpy.data.objects if o.type == "MESH" and any(k in o.name for k in ("PORTE_G", "CAPOT", "PEAU", "JOINT_ROUGE"))]; print("objets", [o.name for o in noms])
for x, y, s in P:
    o0 = Vector((x, s + 3.85, y)) * I; r = []
    for o in noms:
        M = o.matrix_world.inverted(); a = M @ o0; d = (M @ (o0 + Vector((1, 0, 0))) - a).normalized(); ok, q, n, i = o.ray_cast(a, d)
        if ok: r.append((round(((o.matrix_world @ q) - o0).length / I + x, 2), o.name))
    print((x, y, s), sorted(r)[:3])
