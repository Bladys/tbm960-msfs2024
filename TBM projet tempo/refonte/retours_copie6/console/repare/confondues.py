# faces confondues de CON_001, avec le SENS des normales : meme sens = scintille ; sens oppose = feuille a deux faces
import bpy,sys,numpy as np; from mathutils import Vector; from mathutils.bvhtree import BVHTree; T="H:/TBM 980/TBM 960/TBM projet tempo/"
def dedans(p,t):
    # la projection de p, le long de la normale, tombe-t-elle DANS l'autre triangle (marge 2 %)
    e1,e2,w=t[1]-t[0],t[2]-t[0],p-t[0]; a,b,c=e1@e1,e1@e2,e2@e2; d,e=w@e1,w@e2; q=a*c-b*b
    if q<=0: return False
    u=(c*d-b*e)/q; v=(a*e-b*d)/q; return u>.02 and v>.02 and u+v<.98
for nom,f in (("avant",T+"refonte/porte6/avant_montage/retours6_console/sorties/console/console_bas.blend"),("apres",T+"cockpit_d/zones/console/sortie/console_bas.blend")):
    with bpy.data.libraries.load(f) as (a,b): b.objects=[x for x in a.objects if x in("CON_001","CON_001_TOILE")]
    for o in list(b.objects):
        m=o.data; m.calc_loop_triangles(); V=np.array([o.matrix_world@v.co for v in m.vertices]); I=np.array([t.vertices[:] for t in m.loop_triangles]); N=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]]); S=np.linalg.norm(N,axis=1); N/=np.maximum(S,1e-15)[:,None]; B=BVHTree.FromPolygons(V.tolist(),I.tolist(),all_triangles=True); g=np.random.default_rng(1); R=[]
        q=np.repeat(np.arange(len(I)),12); q=np.concatenate([q,g.choice(len(I),60000,p=S/S.sum())]); w=g.dirichlet((2,2,2),len(q)); P=np.einsum("nk,nkc->nc",w,V[I[q]])
        for a,p in zip(q,P):
            for co,no,j,d in B.find_nearest_range(Vector(p),.03e-3):
                if j!=a and len(set(I[a])&set(I[j]))<2 and abs(N[a]@N[j])>.995 and dedans(np.array(p),V[I[j]]): R.append((a,j,N[a]@N[j],d*1000,*p,m.materials[0].name if 0 else 0))
        R=np.array(R,float).reshape(-1,8); K={(int(min(r[0],r[1])),int(max(r[0],r[1]))):r for r in R}; me=[r for r in K.values() if r[2]>0]; op=[r for r in K.values() if r[2]<0]; print(nom,o.name,"triangles",len(I),"paires meme sens",len(me),"opposees",len(op))
        for n,L in(("MEME",me),("OPPOSE",op)):
            if L: L=np.array(L); print("  ",n,"distance mm",L[:,3].min().round(4),L[:,3].max().round(4),"aire mm2 max",(S[L[:,0].astype(int)].max()*5e5).round(3),"lieu mini",L[:,4:7].min(0).round(4),"maxi",L[:,4:7].max(0).round(4))
