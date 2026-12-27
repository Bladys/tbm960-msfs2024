# surfaces confondues tournees du meme cote (scintillement) : meme objet ou objets differents, porte fermee
import bpy, sys, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import Counter, defaultdict
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254; EPS=.006*IN
V=[];T=[];O=[];C=[];M=[]; noms=[]
for o in sorted(bpy.data.objects,key=lambda x:x.name):
    if o.type!="MESH" or o.hide_render: continue
    m=o.data; m.calc_loop_triangles(); mw=np.array(o.matrix_world); v=np.array([w.co for w in m.vertices]); 
    if not len(v): continue
    v=v@mw[:3,:3].T+mw[:3,3]; b=len(V); V+= [tuple(x) for x in v]; k=len(noms); noms.append(o.name)
    par=list(range(len(v)))
    def f(x):
        while par[x]!=x: par[x]=par[par[x]]; x=par[x]
        return x
    for t in m.loop_triangles: a,c,d=t.vertices; par[f(a)]=f(c); par[f(c)]=f(d)
    for t in m.loop_triangles: T.append(tuple(i+b for i in t.vertices)); O.append(k); C.append(b+f(t.vertices[0])); M.append(m.materials[t.material_index].name if m.materials else "")
B=BVHTree.FromPolygons(V,T); P=np.array(V); T_=np.array(T); N=np.cross(P[T_[:,1]]-P[T_[:,0]],P[T_[:,2]]-P[T_[:,0]]); L=np.linalg.norm(N,axis=1); N/=np.maximum(L,1e-15)[:,None]; ar=L/2/IN**2
R=defaultdict(lambda:[0.,0,None])
for i,t in enumerate(T):
    if not noms[O[i]].startswith("PC_") or ar[i]<.0004: continue
    q=P[list(t)]
    for w in ((1/3,1/3,1/3),(.7,.15,.15),(.15,.7,.15),(.15,.15,.7)):
        s=q.T@np.array(w)
        for loc,n,j,d in B.find_nearest_range(Vector(s),EPS):
            if j==i or C[j]==C[i] or N[i]@N[j]<.97: continue
            # projection a l'interieur du triangle voisin
            e=np.array(loc)-s
            if np.linalg.norm(e-N[i]*(e@N[i]))>.02*IN: continue
            k=(noms[O[i]],noms[O[j]]); r=R[k]; r[0]+=ar[i]/4; r[1]+=1; r[2]=(round(s[0]/IN,2),round(s[2]/IN,2),round(-s[1]/IN,2),M[i],M[j],round(abs(float(e@N[i]))/IN,4)); break
for k,r in sorted(R.items(),key=lambda x:-x[1][0]):
    if r[0]>.004: print("COPLAN %-22s / %-22s %.3f po2  %d points  ex. %s"%(k[0],k[1],r[0],r[1],r[2]))
print("COPLAN fin", len(T))
