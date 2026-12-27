"""degi.py -- fichier.blend : pour chaque morceau du degivrage, part des points dans l'epaisseur de la glace"""
import sys, bpy, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254
def H(o):
    me=o.data; n=len(me.vertices); v=np.empty(3*n); me.vertices.foreach_get("co",v); v=v.reshape(-1,3)/IN; return np.stack([v[:,0],v[:,2],-v[:,1]],1),[tuple(p.vertices) for p in me.polygons]
v,p=H(bpy.data.objects["VITRE_PB_G"]); b=BVHTree.FromPolygons(v.tolist(),p); x,f=H(bpy.data.objects["VITRE_PB_DEGIVRAGE"]); r=list(range(len(x)))
def t(i):
    while r[i]!=i: r[i]=r[r[i]]; i=r[i]
    return i
for q in f:
    a=t(q[0])
    for w in q[1:]: r[t(w)]=a
G={}
for q in f: G.setdefault(t(q[0]),[]).append(q)
u=np.array([.3713,.5571,.7431]); u/=np.linalg.norm(u); U2=[u,np.array([.1,.8,.59])/np.linalg.norm([.1,.8,.59]),np.array([-.2,.7,.69])/np.linalg.norm([-.2,.7,.69])]
for k,qs in G.items():
    pts=[]
    for q in qs:
        for i in range(1,len(q)-1):
            a,b_,c=x[q[0]],x[q[i]],x[q[i+1]]; n=max(1,int(np.ceil(max(np.linalg.norm(b_-a),np.linalg.norm(c-a),np.linalg.norm(c-b_))/.2)))
            for s in range(n+1):
                for w in range(n+1-s): pts.append(a+(b_-a)*s/n+(c-a)*w/n)
    pts=np.array(pts)
    if pts[:,0].mean()<0: continue
    ins=0
    for z in pts:
        vote=0
        for uu in U2:
            n=0; c=Vector(z)
            for _ in range(12):
                h=b.ray_cast(c,Vector(uu))
                if h[0] is None: break
                n+=1; c=h[0]+Vector(uu)*1e-4
            vote+=n%2
        ins+=vote>=2
    print("morceau de %4d faces, centre %s : %5.1f %% dans le verre"%(len(qs),pts.mean(0).round(1).tolist(),100*ins/len(pts)))
