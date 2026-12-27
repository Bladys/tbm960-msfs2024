"""verre_marge.py -- fichier.blend : ecart entre la face interieure des glaces et les pieces voisines du module (negatif : la piece entre dans le verre)"""
import sys, bpy, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254
def H(o):
    me=o.data; n=len(me.vertices); v=np.empty(3*n); me.vertices.foreach_get("co",v); v=v.reshape(-1,3)/IN; return np.stack([v[:,0],v[:,2],-v[:,1]],1),[tuple(p.vertices) for p in me.polygons]
def points(v,p,pas=.25):
    out=[]
    for q in p:
        for i in range(1,len(q)-1):
            a,b,c=v[q[0]],v[q[i]],v[q[i+1]]; k=max(1,int(np.ceil(max(np.linalg.norm(b-a),np.linalg.norm(c-a),np.linalg.norm(c-b))/pas)))
            for s in range(k+1):
                for t in range(k+1-s): out.append(a+(b-a)*s/k+(c-a)*t/k)
    return np.array(out)
for verre,pre in (("VITRE_PB_G",("VITRE_PB_","CABINE_")),("VITRE_PB_D",("VITRE_PB_","CABINE_")),("VITRE_DROITE",("VITRE_DROITE_","CABINE_")),("VITRE_PILOTE",("VITRE_PILOTE_","PP_"))):
    v,p=H(bpy.data.objects[verre]); b=BVHTree.FromPolygons(v.tolist(),p); lo,hi=v.min(0)-.5,v.max(0)+.5
    for o in bpy.data.objects:
        if o.type!="MESH" or not o.name.startswith(pre) or o.name in ("VITRE_PB_G","VITRE_PB_D","VITRE_DROITE","VITRE_PILOTE"): continue
        x,f=H(o); q=points(x,f); q=q[((q>lo)&(q<hi)).all(1)]
        if not len(q): continue
        u=np.array([.3713,.5571,.7431]); u/=np.linalg.norm(u); ded=[]
        for z in q:
            n=0; c=Vector(z)
            for _ in range(12):
                h=b.ray_cast(c,Vector(u))
                if h[0] is None: break
                n+=1; c=h[0]+Vector(u)*1e-4
            if n%2: d=b.find_nearest(Vector(z)); ded.append((d[3],z))
        if ded:
            ded.sort(key=lambda t:-t[0]); print("%-14s %-26s points dans le verre %5d / %d, enfoncement max %.3f in vers %s"%(verre,o.name,len(ded),len(q),ded[0][0],ded[0][1].round(1).tolist()))
