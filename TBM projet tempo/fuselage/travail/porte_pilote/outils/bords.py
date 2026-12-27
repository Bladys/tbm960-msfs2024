import bpy, sys, bmesh
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
for n in a[1].split(","):
    o = bpy.data.objects[n]; b = bmesh.new(); b.from_mesh(o.data); I = 1 / .0254; q = lambda v: (round(v.co.x * I, 2), round(v.co.z * I, 2), round(-v.co.y * I, 2)); E = [e for e in b.edges if len(e.link_faces) != 2]
    print("BORDS", n, len(E))
    for e in E[:14]: print("   BORD", [q(v) for v in e.verts], len(e.link_faces))
