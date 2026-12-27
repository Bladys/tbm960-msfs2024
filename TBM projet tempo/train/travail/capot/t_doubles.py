# t_doubles.py : faces jumelles (memes sommets, sens oppose) par piece
import bpy, sys, bmesh
A = sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
for o in bpy.data.objects:
    if o.type != "MESH": continue
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-6); d = {}; n = 0; ar = 0
    for f in bm.faces:
        k = frozenset(v.index for v in f.verts)
        if k in d: n += 1; ar = max(ar, f.calc_area()/ (0.0254**2)); print("JUM", o.name, len(f.verts), [round(c/0.0254, 2) for c in f.calc_center_median()], round(f.calc_area()/(0.0254**2), 5)) if o.name.startswith("CAPOT") else None
        d[k] = f
    if n: print("JUMELLES", o.name, n, "aire max in2", round(ar, 5))
    bm.free()
