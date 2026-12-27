# largeur des joints entre carenages : distance des chants d'une piece a la piece voisine, tous les .1 po
import sys, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--")+1]); I=.0254; D={}
for n in ("AV_G","DESSOUS_G","AR_G","COIN","AV_D","DESSOUS_D","AR_D"):
    o=bpy.data.objects.get("KARMAN_CARENAGE_"+n if n!="COIN" else "KARMAN_COIN_CARENAGE")
    if o is None: continue
    me=o.data; me.calc_loop_triangles(); V=np.array([v.co[:] for v in me.vertices])/I; X=np.stack([V[:,0],V[:,2],-V[:,1]],1); T=np.array([t.vertices[:] for t in me.loop_triangles]); M=[me.materials[t.material_index].name for t in me.loop_triangles]
    N=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]); N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12); ar={}
    for k,t in enumerate(T):
        for i in range(3): ar.setdefault(tuple(sorted((int(t[i]),int(t[(i+1)%3])))),[]).append(k)
    vifs=[e for e,f in ar.items() if len(f)==2 and N[f[0]]@N[f[1]]<.75]; D[n]=(X,T,BVHTree.FromPolygons(X.tolist(),T.tolist()),vifs)
for a in D:
    for b in D:
        if a==b: continue
        X,_,_,E=D[a]; B=D[b][2]; L=[]
        for i,j in E:
            m=max(1,int(np.linalg.norm(X[j]-X[i])/.1))
            for u in np.linspace(0,1,m+1):
                p=X[i]+u*(X[j]-X[i]); r=B.find_nearest(Vector(p),.16)
                if r[0] is not None: L.append((r[3],tuple(p.round(1))))
        if len(L)>20:
            L=np.array([(d,*p) for d,p in L]); print("JOINT %-10s -> %-10s %5d points  mini %.3f  5%% %.3f  mediane %.3f  95%% %.3f  maxi %.3f"%(a,b,len(L),L[:,0].min(),*np.percentile(L[:,0],[5,50,95]),L[:,0].max()),"mini en",L[L[:,0].argmin(),1:].tolist(),"serres:",sorted({tuple(x.tolist()) for x in L[L[:,0]<.035][:,1:]})[:14],"larges:",[x.tolist() for x in L[L[:,0]>.13][::max(1,int((L[:,0]>.13).sum()//4)),1:]][:4])
