import sys, bpy
A = sys.argv[sys.argv.index("--") + 1:]; R = []
for f in A:
    bpy.ops.wm.open_mainfile(filepath=f); d = {}
    for o in bpy.data.objects:
        if o.type == "MESH": o.data.calc_loop_triangles(); d[o.name] = len(o.data.loop_triangles)
    R.append(d)
a, b = R
for n in sorted(set(a) | set(b), key=lambda n: -(b.get(n, 0) - a.get(n, 0))):
    if a.get(n, 0) != b.get(n, 0): print("%-34s %6d -> %6d  %+d" % (n, a.get(n, 0), b.get(n, 0), b.get(n, 0) - a.get(n, 0)))
