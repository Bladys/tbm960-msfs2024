import bpy, sys, bmesh
from mathutils import Vector
A = sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); I = .0254
o = bpy.data.objects["CAPOT_INF_INT"]; bm = bmesh.new(); bm.from_mesh(o.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-6)
for f in bm.faces:
    c = f.calc_center_median() / I
    # repere Blender : (x, -z, y) selon l'export ; on affiche brut
    if abs(abs(c[1]) - 44.89) < .02 or abs(abs(c[2]) - 44.89) < .02:
        print("FACE", len(f.verts), "aire", round(f.calc_area()/I**2, 4), "n", [round(x, 2) for x in f.normal], [[round(x/I, 3) for x in v.co] for v in f.verts][:14], "liens", [len(e.link_faces) for e in f.edges][:14])
