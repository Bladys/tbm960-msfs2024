# blender : charge des modules construits, verifie dos devant face (rayons) et liste les objets ; sortie texte
import sys, bpy, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
A=sys.argv[sys.argv.index("--")+1:]; IN=.0254
def charge(f,noms=None):
    with bpy.data.libraries.load(f) as (a,b): b.objects=[n for n in a.objects if noms is None or any(n.startswith(x) for x in noms)]
    return [o for o in b.objects if o is not None and o.type=="MESH"]
def data(o):
    m=o.data; m.calc_loop_triangles(); V=np.zeros(3*len(m.vertices)); m.vertices.foreach_get("co",V); V=V.reshape(-1,3); M=np.array(o.matrix_world); V=(V@M[:3,:3].T+M[:3,3])/IN; V=V[:,[0,2,1]]*[1,1,-1]; T=np.zeros(3*len(m.loop_triangles),int); m.loop_triangles.foreach_get("vertices",T); T=T.reshape(-1,3); return V,T
def dos(o,n=8,lim=.6,boite=None,eyes=()):
    V,T=data(o); A_,B,C=V[T[:,0]],V[T[:,1]],V[T[:,2]]; N=np.cross(B-A_,C-A_); ar=np.linalg.norm(N,axis=1)/2; N/=np.maximum(2*ar,1e-12)[:,None]; bvh=BVHTree.FromPolygons(V.tolist(),T.tolist()); rng=np.random.default_rng(1); bad=[]; tot=0
    for i in np.nonzero(ar>1e-4)[0]:
        c=(A_[i]+B[i]+C[i])/3
        if boite is not None and ((c<boite[0])|(c>boite[1])).any(): continue
        k=max(1,int(min(400,round(ar[i]*n)))); u,v=rng.random((2,k)); g=u+v>1; u[g],v[g]=1-u[g],1-v[g]
        for x in A_[i]+u[:,None]*(B-A_)[i]+v[:,None]*(C-A_)[i]:
            tot+=1; dirs=[N[i]]+[ (e-x)/np.linalg.norm(e-x) for e in eyes if (e-x)@N[i]>0]
            for d in dirs:
                p,nn,j,t=bvh.ray_cast(Vector((x+d*1e-3).tolist()),Vector(d.tolist()),lim)
                if p is not None and j!=i and np.dot(N[j],d)>1e-3: bad.append((t,*x)); break
    s="%-30s points %6d derriere un dos %5d (%.2f %%)"%(o.name,tot,len(bad),100*len(bad)/max(tot,1))
    if bad: b=np.array(bad); s+=" recul med %.2f max %.2f boite %s %s"%(np.median(b[:,0]),b[:,0].max(),np.round(b[:,1:].min(0),1),np.round(b[:,1:].max(0),1))
    print(s,flush=True); return bad
E=[np.array(e,float) for e in ((11,25,-135),(-11,25,-135),(0,20,-190))]
for spec in A:
    f,noms=spec.split("::"); 
    for o in charge(f,noms.split(",")): dos(o,n=float(20),eyes=E)
