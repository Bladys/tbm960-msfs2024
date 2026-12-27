import bpy, sys
from mathutils import Vector
F = sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath=F)
IN = .0254
for o in sorted(bpy.data.objects, key=lambda o:o.name):
    if o.type == "MESH":
        B = [o.matrix_world @ Vector(c) for c in o.bound_box]
        P = [(p.x/IN, p.z/IN, -p.y/IN) for p in B]
        lo = [min(p[i] for p in P) for i in range(3)]; hi = [max(p[i] for p in P) for i in range(3)]
        o.data.calc_loop_triangles()
        print("OBJ %-34s mod=%-16s par=%-22s tri=%6d v=%6d x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f" % (o.name, o.get("module",""), o.parent.name if o.parent else "-", len(o.data.loop_triangles), len(o.data.vertices), lo[0],hi[0],lo[1],hi[1],lo[2],hi[2]))
    elif o.type=="EMPTY" and (o.name.startswith("AXE_") or o.name.startswith("PP_")):
        print("EMPTY", o.name, o.parent.name if o.parent else "-")
