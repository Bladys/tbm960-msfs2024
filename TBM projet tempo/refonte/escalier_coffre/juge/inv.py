import bpy, sys, collections
from mathutils import Vector
A=sys.argv[sys.argv.index("--")+1:]; IN=.0254
bpy.ops.wm.open_mainfile(filepath=A[0])
H=lambda q:(q[0]/IN,q[2]/IN,-q[1]/IN)
bpy.context.view_layer.update()
T=S=0; mods=collections.defaultdict(lambda:[0,0,0])
for o in sorted(bpy.data.objects,key=lambda o:o.name):
    if o.type!="MESH": 
        continue
    me=o.data; me.calc_loop_triangles()
    P=[H(o.matrix_world@Vector(c)) for c in o.bound_box]
    lo=[min(p[i] for p in P) for i in range(3)]; hi=[max(p[i] for p in P) for i in range(3)]
    mats=",".join(m.name.replace("TBM960_","") for m in me.materials if m)
    print("OBJ %-34s mod=%-10s tri=%6d x %6.1f %6.1f y %6.1f %6.1f z %7.1f %7.1f %s parent=%s"%(o.name,o.get("module"),len(me.loop_triangles),lo[0],hi[0],lo[1],hi[1],lo[2],hi[2],mats,o.parent.name if o.parent else None))
