import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/cabine/src")
import file_attente, bpy
import numpy as np
import mouvement_fus as K
from mathutils.bvhtree import BVHTree
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/cabine/t/fus0.blend")
def geo(n):
    o=bpy.data.objects[n]; me=o.data; me.calc_loop_triangles(); c=np.empty(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; return np.stack([c[:,0],c[:,2],-c[:,1]],1)/.0254, [tuple(t.vertices) for t in me.loop_triangles], o.get("os")
R,tr,osn=geo("ISSUE_REBORD"); b=BVHTree.FromPolygons(R.tolist(),tr); print("os",osn)
for n in ("CABINE_SURPIQURES_PASSAGERS","CABINE_SIEGES_PASSAGERS"):
    Q,_,_=geo(n)
    for e in (.5,.58,.6,.61,.62,.63,.65,.7):
        M=K.etat(issue=e)[osn]; G=np.linalg.inv(np.array(M,float)); q=Q@G[:3,:3].T+G[:3,3]; w=((q>R.min(0)-1)&(q<R.max(0)+1)).all(1); best=9; dedans=0
        for p in q[w]:
            r=b.find_nearest(Vector(p)); d=(Vector(p)-r[0]).length; s=(Vector(p)-r[0]).dot(r[1]); 
            if s<0: dedans=max(dedans,d)
            best=min(best,d)
        print(n[7:17],e,"points",int(w.sum()),"plus proche",round(best,3),"dedans",round(dedans,3))
