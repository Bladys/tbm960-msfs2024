import bpy, sys
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
for n in A[1].split(","):
    o = bpy.data.objects.get(n)
    if o is None: print(n, "absent"); continue
    P = [o.matrix_world @ v.co for v in o.data.vertices]; k = 1 / .0254
    print(n, len(o.data.polygons), "x", round(min(p.x for p in P) * k, 2), round(max(p.x for p in P) * k, 2), " haut", round(min(p.z for p in P) * k, 2), round(max(p.z for p in P) * k, 2), " recul (Y blender)", round(min(p.y for p in P) * k, 2), round(max(p.y for p in P) * k, 2))
