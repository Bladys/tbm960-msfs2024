import sys, bpy, collections
f = sys.argv[sys.argv.index("--") + 1]; bpy.ops.wm.open_mainfile(filepath=f); C = collections.Counter(); T = collections.Counter(); ex = {}
for o in bpy.data.objects:
    k = (o.type, str(o.get("module")), o.parent.name if o.parent else "-") if len(sys.argv) > sys.argv.index("--") + 2 else (o.type, str(o.get("module")))
    C[k] += 1; ex.setdefault(k, []).append(o.name)
    if o.type == "MESH": T[k] += sum(len(p.vertices) - 2 for p in o.data.polygons)
for k, n in sorted(C.items()): print(k, n, T[k], ex[k][:6])
print("materiaux", [m.name for m in bpy.data.materials][:80])
