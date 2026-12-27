# Blender en arriere-plan : lit le .blend fourni (sans executer de script) et liste collections, objets, pivots, boites
import bpy, sys, json
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=sys.argv[-2], load_ui=False, use_scripts=False)
R = {}
for c in bpy.data.collections:
    L = []
    for o in c.objects:
        q = [o.matrix_world @ Vector(b) for b in o.bound_box] if o.type in ("MESH", "CURVE") else []
        L.append(dict(nom=o.name, type=o.type, pivot=[round(v, 4) for v in o.matrix_world.translation], mini=[round(min(p[k] for p in q), 4) for k in range(3)] if q else None, maxi=[round(max(p[k] for p in q), 4) for k in range(3)] if q else None, tri=sum(len(p.vertices) - 2 for p in o.data.polygons) if o.type == "MESH" else 0, parent=o.parent.name if o.parent else None))
    R[c.name] = L
open(sys.argv[-1], "w", encoding="utf-8").write(json.dumps(R, indent=0, ensure_ascii=False))
for k in sorted(R):
    print("==", k)
    for o in R[k][:24]: print("  ", o["nom"], o["type"], o["tri"], "pivot", o["pivot"], o["mini"], o["maxi"])
