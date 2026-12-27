import sys; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0]=[W+"commun",W+"gpu"]
import chemin, file_attente, bpy, numpy as np, pieces_gpu_marquages as PM
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
for d in PM.DECORS:
    if d["nom"] not in a[1:]: continue
    o=bpy.data.objects[d["sur"]]; me=o.data; V=[o.matrix_world@v.co for v in me.vertices]; t=BVHTree.FromPolygons(V,[tuple(p.vertices) for p in me.polygons])
    c,n,x=(np.array(d[k],float) for k in "onx"); y=np.cross(n,x); sw=lambda p:Vector((p[0]*.0254,-p[2]*.0254,p[1]*.0254)); sd=lambda p:Vector((p[0],-p[2],p[1])); print(d["nom"],"sur",d["sur"])
    for v in np.linspace(.5,-.5,7):
        print("  "," ".join("%6s"%("--" if (q:=t.ray_cast(sw(c+x*d["l"]*u+y*d["h"]*v+n*2.5),sd(-n),.2))[0] is None else "%.2f"%((2.5*.0254-q[3])*1000)) for u in np.linspace(-.5,.5,15)))
