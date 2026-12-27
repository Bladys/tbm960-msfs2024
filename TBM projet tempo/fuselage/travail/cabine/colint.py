# colint.py fichier.blend [min] : penetrations entre mes propres pieces
import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import file_attente
import numpy as np, bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/cabine/"+A[0]); MIN=float(A[1]) if len(A)>1 else .15; P=[]
for o in bpy.data.objects:
    if o.type!="MESH" or not o.name.startswith("CABINE_"): continue
    me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; H=np.stack([c[:,0],c[:,2],-c[:,1]],1)/.0254; me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",t); t=t.reshape(-1,3)
    P.append((o.name,H,BVHTree.FromPolygons(H.tolist(),t.tolist()),H.min(0),H.max(0)))
di=Vector((.3713,.7319,.5714)).normalized(); R=[]
for i,p in enumerate(P):
    for q in P[i+1:]:
        pire=0; ou=None; nb=0
        for a,b in ((p,q),(q,p)):
            m=np.all((a[1]>b[3]-.01)&(a[1]<b[4]+.01),1)
            for v in a[1][m]:
                r=b[2].find_nearest(Vector(v))
                if r[0] is None: continue
                d=(Vector(v)-r[0]).dot(r[1])
                if d<-MIN:
                    n=0; o_=Vector(v)
                    while n<40:
                        h=b[2].ray_cast(o_,di)
                        if h[0] is None: break
                        n+=1; o_=h[0]+di*1e-4
                    if n%2:
                        nb+=1
                        if -d>pire: pire=-d; ou=v
        if pire: R.append((pire,nb,p[0][7:],q[0][7:],ou))
for r in sorted(R,key=lambda r:-r[0]): print("INT %-22s %-22s %.2f  n %4d  (%.1f, %.1f, %.1f)"%(r[2],r[3],r[0],r[1],*r[4]))
