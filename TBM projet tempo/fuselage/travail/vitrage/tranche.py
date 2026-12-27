"""tranche.py -- fichier.blend [matiere] : points de la tranche grise du cadre interieur qui entrent dans l'une des glaces du pare-brise, par troncon (a)"""
import sys, bpy, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254; mat=A[1] if len(A)>1 else "cadre_porte_gris"
def H(o):
    me=o.data; n=len(me.vertices); v=np.empty(3*n); me.vertices.foreach_get("co",v); v=v.reshape(-1,3)/IN; return np.stack([v[:,0],v[:,2],-v[:,1]],1)
G=[]
for n in ("VITRE_PB_G","VITRE_PB_D"):
    o=bpy.data.objects[n]; G.append(BVHTree.FromPolygons(H(o).tolist(),[tuple(p.vertices) for p in o.data.polygons]))
o=bpy.data.objects["VITRE_PB_CADRE_INT"]; v=H(o); u=Vector((.3713,.5571,.7431)).normalized(); tot=0; ded=[]
for p in o.data.polygons:
    if mat not in o.material_slots[p.material_index].name: continue
    q=[v[i] for i in p.vertices]
    for i in range(1,len(q)-1):
        for s in np.linspace(.02,.98,14):
            for t in np.linspace(.02,.98,7):
                if s+t>1: continue
                z=q[0]+(q[i]-q[0])*s+(q[i+1]-q[0])*t; tot+=1
                for b in G:
                    n=0; c=Vector(z)
                    for _ in range(12):
                        h=b.ray_cast(c,u,200)
                        if h[0] is None: break
                        n+=1; c=h[0]+u*1e-4
                    if n%2: ded.append(np.r_[z,b.find_nearest(Vector(z))[3]])
D=np.array(ded) if ded else np.zeros((0,4)); print("tranche :",len(D),"points dans le verre sur",tot)
if len(D):
    k=np.round(np.stack([np.sign(D[:,0]),D[:,2]],1)).astype(int)
    for g in sorted({tuple(x) for x in k}): m=(k==g).all(1); print("  cote %+d a %d : %d points, enfoncement max %.3f, vers %s"%(g[0],g[1],m.sum(),D[m,3].max(),D[m][D[m,3].argmax()][:3].round(2).tolist()))
