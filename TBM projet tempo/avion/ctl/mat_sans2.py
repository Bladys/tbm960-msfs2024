import bpy, sys, collections
A = sys.argv[sys.argv.index("--") + 1:]; sys.dont_write_bytecode = True; sys.path.insert(0, A[1])
from finitions import F
import decors as DE
bpy.ops.wm.open_mainfile(filepath=A[0]); noms = {"decor_" + d["nom"] for d in DE.DECORS}; print("MATSANS finitions", len(F), "decors", len(noms))
for o in bpy.data.objects:
    if o.type != "MESH": continue
    for i, s in enumerate(o.material_slots):
        m = s.material
        if m is None or not (m.name in F or m.name in noms): print("MATSANS", o.name, o.get("atlas"), m and m.name, sum(p.material_index == i for p in o.data.polygons))
