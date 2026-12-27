import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/cabine/src")
import file_attente, bpy
import numpy as np
import articulation_fus as AF
from mathutils.bvhtree import BVHTree
from mathutils import Vector
O="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/cabine/im/"
bpy.ops.wm.open_mainfile(filepath="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/cabine/t/fus0.blend")
def geo(n):
    o=bpy.data.objects[n]; me=o.data; me.calc_loop_triangles(); P=np.empty(len(me.vertices)*3); me.vertices.foreach_get("co",P); P=P.reshape(-1,3); M=np.array(o.matrix_world); return (P@M[:3,:3].T+M[:3,3]), [tuple(t.vertices) for t in me.loop_triangles]
R,tr=geo("ISSUE_REBORD"); S={n:geo(n) for n in ("CABINE_SIEGES_PASSAGERS","CABINE_SURPIQURES_PASSAGERS")}
M0=AF.etat(); k=[n for n in M0 if "ISSUE" in n.upper()]; print(k)
for e in (.5,.55,.58,.6,.62,.65,.7):
    M=AF.etat(issue=e); A=np.array(M[k[0]],float)@np.linalg.inv(np.array(M0[k[0]],float)); V=R@A[:3,:3].T+A[:3,3]; b=BVHTree.FromPolygons([Vector(v) for v in V],tr)
    for n,(Q,_) in S.items():
        w=(Q>V.min(0)-.01).all(1)&(Q<V.max(0)+.01).all(1); q=Q[w]; pire=0; ou=None
        for p in q:
            c,nn,i,d=b.find_nearest(Vector(p))
            if (Vector(p)-c).dot(nn)<0 and d>pire: pire=d; ou=p
        print(e,n[7:14],"points",int(w.sum()),"enfoncement",round(pire/.0254,3),None if ou is None else (np.array([ou[0],ou[2],ou[1]])/.0254).round(2).tolist())
