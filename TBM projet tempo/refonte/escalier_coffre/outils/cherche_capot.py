import sys, bpy
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254; k = 0; P = {}
for o in bpy.data.objects:
    if o.type != "MESH": continue
    P.setdefault(o.name.split("_")[0], []).append(o.name)
    c = [o.matrix_world @ Vector(v) for v in o.bound_box]; b = [(min(q[i] for q in c) / IN, max(q[i] for q in c) / IN) for i in range(3)]; x, y, z = b[0], b[2], (-b[1][1], -b[1][0])
    if x[1] > 18 and y[0] < -12 and z[0] < -66 and z[1] > -72 and not o.name.startswith(("GPU_", "SOUTE")): print("PRES", o.name, o.library, [round(v, 1) for q in (x, y, z) for v in q]); k += 1
print("NOMS", {a: len(b) for a, b in sorted(P.items(), key=lambda t: -len(t[1]))[:40]})
