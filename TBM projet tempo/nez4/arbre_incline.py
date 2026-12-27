import bpy, sys, numpy as np
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index("--")+1:]; sys.path.insert(0,A[1]); sys.dont_write_bytecode=True; IN=.0254
import cotes as C
bpy.ops.wm.open_mainfile(filepath=A[0])
def pts(o):
    M=np.array(o.matrix_world); v=np.empty(3*len(o.data.vertices)); o.data.vertices.foreach_get("co",v); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]; return np.stack([v[:,0],v[:,2],-v[:,1]],1)/IN
o=bpy.data.objects["ARBRE_HELICE"]; P=pts(o); print("ARBRE a %.2f a %.2f"%(P[:,2].min(),P[:,2].max()))
r=np.hypot(P[:,0],P[:,1])
for a in np.arange(np.floor(P[:,2].min()*2)/2,P[:,2].max()+.01,.5):
    m=np.abs(P[:,2]-a)<.25
    if m.any(): print("   a %.1f  r %.2f a %.2f"%(a,r[m].min(),r[m].max()))
T=C.calage(); Q=P@T[:3,:3].T+T[:3,3]
fa=[tuple(p.vertices) for p in o.data.polygons]
for nom,X in (("droit",P),("incline",Q)):
    t=BVHTree.FromPolygons(X.tolist(),fa)
    for n in bpy.data.objects:
        if n.type!="MESH" or n is o or not len(n.data.polygons): continue
        p=pts(n)
        if p[:,2].max()<P[:,2].min()-1 or np.hypot(p[:,0],p[:,1]).min()>6: continue
        u=BVHTree.FromPolygons(p.tolist(),[tuple(q.vertices) for q in n.data.polygons]); c=t.overlap(u)
        if c: 
            i=np.array(c)[:,0]; cc=np.array([X[list(fa[j])].mean(0) for j in np.unique(i)]); print(nom,n.name,len(c),"croisements, a %.2f a %.2f, r %.2f a %.2f"%(cc[:,2].min(),cc[:,2].max(),np.hypot(cc[:,0],cc[:,1]).min(),np.hypot(cc[:,0],cc[:,1]).max()))
