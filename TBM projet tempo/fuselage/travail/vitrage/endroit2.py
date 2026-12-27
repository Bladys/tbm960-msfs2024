"""endroit.py -- fichier.blend [prefixes] : faces dont le dos est plus degage que l'endroit (normales a l'envers), par objet et par ilot.
Pour chaque face, 24 rayons de chaque cote ; degagement = distance moyenne libre plafonnee a 3 in"""
import sys, bpy, numpy as np, time
from mathutils.bvhtree import BVHTree
from mathutils import Vector
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254; PRE=tuple((A[1] if len(A)>1 else "VITRE_,ISSUE_,ETIQUETTE_").split(","))
def H(o):
    me=o.data; n=len(me.vertices); v=np.empty(3*n); me.vertices.foreach_get("co",v); v=v.reshape(-1,3)/IN; return np.stack([v[:,0],v[:,2],-v[:,1]],1),[tuple(p.vertices) for p in me.polygons]
V=[];P=[];D={}
for o in bpy.data.objects:
    if o.type=="MESH": v,p=H(o); D[o.name]=(v,p); k=len(V); V+=v.tolist(); P+=[tuple(i+k for i in q) for q in p]
b=BVHTree.FromPolygons(V,P); g=np.random.RandomState(1); u=g.normal(size=(10,3)); u/=np.linalg.norm(u,axis=1,keepdims=True); t0=time.time(); LIM=3.0; tot=0
for nom,(v,p) in D.items():
    if not nom.startswith(PRE): continue
    r=list(range(len(v)))
    def f(i):
        while r[i]!=i: r[i]=r[r[i]]; i=r[i]
        return i
    for q in p:
        a=f(q[0])
        for w in q[1:]: r[f(w)]=a
    R={}
    for q in p:
        x=v[list(q)]; c=x.mean(0); n=np.zeros(3)
        for i in range(1,len(q)-1): n+=np.cross(x[i]-x[0],x[i+1]-x[0])
        s=np.linalg.norm(n)
        if s<1e-7: continue
        n/=s; m=[]
        for si in (1,-1):
            w=u*np.sign(u@n)[:,None]*si; d=0.0
            for z in w:
                h=b.ray_cast(Vector(c+si*n*.002),Vector(z),LIM); d+=LIM if h[0] is None else h[3]
            m.append(d/len(w))
        e=R.setdefault(f(q[0]),[0,0.0,0,0.0,[]]); e[0]+=1; e[1]+=s/2
        if m[1]>m[0]+.25: e[2]+=1; e[3]+=s/2; e[4].append((c.round(1).tolist(),round(m[0],2),round(m[1],2)))
    B=[(k,e) for k,e in R.items() if e[2]>=.8*e[0]]; tot+=len(B)
    if B:
        print("%-28s ouvert %s : %d ilots entierement a l envers sur %d"%(nom,bpy.data.objects[nom].get("ouvert",0),len(B),len(R)))
        for k,e in sorted(B,key=lambda t:-t[1][3])[:6]: print("      ilot : %d/%d faces, aire %.2f/%.2f  ex. %s"%(e[2],e[0],e[3],e[1],e[4][:2]))
print("total",tot,"%.0f s"%(time.time()-t0))
