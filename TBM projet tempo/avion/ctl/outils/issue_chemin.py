"""Chemin du panneau de secours : pour chaque avancement, couples de faces qui se coupent et leur place, contre une ou plusieurs pieces fixes."""
import sys; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; sys.path.insert(0,W+"avion/src/fuselage"); sys.dont_write_bytecode=True
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
import mouv_fus_vitrage as MV, cotes_fuselage as F
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254; B=np.array([[1,0,0],[0,0,-1],[0,1,0]],float)
def geo(o):
    me=o.data; V=np.empty(len(me.vertices)*3); me.vertices.foreach_get("co",V); V=V.reshape(-1,3)@B/IN; return V@np.diag([1,1,1]),[tuple(p.vertices) for p in me.polygons]
# Blender (x, -a, y) -> H (x, y, a)
def H(V): return V
FX=[geo(bpy.data.objects[n]) for n in A[2].split(",")]; FX=[(np.stack([v[:,0],v[:,1],v[:,2]],1),f) for v,f in FX]
print("CHEMIN repere",FX[0][0].min(0).round(1),FX[0][0].max(0).round(1))
MO=[n for n in A[1].split(",")]; G=[geo(bpy.data.objects[n]) for n in MO]
T=[BVHTree.FromPolygons(v.tolist(),f,epsilon=0) for v,f in FX]
for e in np.arange(float(A[3]),float(A[4])+1e-9,float(A[5])):
    M=MV.pose(None,dict(issue=float(e)))["ISSUE"]; s=[]
    for n,(v,f) in zip(MO,G):
        w=v@M[:3,:3].T+M[:3,3]; t=BVHTree.FromPolygons(w.tolist(),f,epsilon=0)
        for m,(u,tr) in zip(A[2].split(","),zip(FX,T)):
            c=t.overlap(tr)
            if c:
                P=np.array([w[list(f[i])].mean(0) for i,_ in c]); s.append("%s/%s %d couples en (%.1f..%.1f, %.1f..%.1f, %.1f..%.1f)"%(n,m,len(c),P[:,0].min(),P[:,0].max(),P[:,1].min(),P[:,1].max(),P[:,2].min(),P[:,2].max()))
    print("CHEMIN %.3f"%e," ; ".join(s) or "libre")
