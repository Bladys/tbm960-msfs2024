import bpy,sys
f=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:]
bpy.ops.wm.open_mainfile(filepath=f[0])
import mathutils
for o in sorted(bpy.data.objects,key=lambda o:o.name):
    if o.type!="MESH": continue
    m=o.data; M=o.matrix_world
    xs=[M@v.co for v in m.vertices]
    if not xs: print("NOM",o.name,"vide"); continue
    X=[p.x/.0254 for p in xs]; Y=[p.z/.0254 for p in xs]; A=[-p.y/.0254 for p in xs]
    print("NOM %-34s v%6d f%6d x %7.2f %7.2f  y %7.2f %7.2f  a %8.2f %8.2f  mats %s"%(o.name,len(m.vertices),len(m.polygons),min(X),max(X),min(Y),max(Y),min(A),max(A),",".join(s.material.name if s.material else "-" for s in o.material_slots)[:80]))
