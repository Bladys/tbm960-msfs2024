import sys,numpy as np; Q="H:/TBM 980/TBM 960/TBM projet tempo/refonte/retours_copie6/porte/"; sys.path[:0]=[Q+"src6"]
import pieces6_porte as PO; from scipy.spatial import cKDTree
m=PO.capot_marchepied(); t=m.triangles(); print("triangles",len(t),m.V.min(0).round(2),m.V.max(0).round(2),{x:int((m.T==x).sum()) for x in set(m.T.astype(str))})
A=m.V[t]; g=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]); print("nuls",(np.linalg.norm(g,axis=1)<1e-6).sum(),"sens faux",((g*m.N[t].mean(1)).sum(1)<0).sum())
def sauve():
    T=[]; col={"z_cuir_paroi":(.36,.31,.25,1),"noir_mat":(.02,.02,.02,1)}
    f4=m.F[:,3]>=0; tags=np.r_[m.T.astype(str),m.T.astype(str)[f4]]; assert len(tags)==len(t) and (t[:len(m.F)]==m.F[:,:3]).all()
    for k in set(tags): i=tags==k; T.append(dict(P=m.V[t[i]]*.0254,N=m.N[t[i]],nom="CAPOT_"+k,col=np.array(col[k]),ru=.55))
    np.savez(Q+"w/cap.npz",pieces=np.array(T,object))
sauve()
z=np.load(Q+"w/bal.npz"); 
# jeu : face interieure contre les points balayes
def sem(T,d=.08,rng=np.random.default_rng(2)):
    a=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2; k=np.repeat(np.arange(len(T)),np.maximum(1,np.ceil(a/d**2)).astype(int)); r=np.sqrt(rng.random(len(k)))[:,None]; s=rng.random(len(k))[:,None]; return (1-r)*T[k,0]+r*(1-s)*T[k,1]+r*s*T[k,2]
C=sem(A); tr=cKDTree(C); sys.path.insert(0,"refonte/avion/src"); import gltf_np as G
P="cockpit_d/integration/final/projet/model/TBM960_%s_LOD0.gltf"; M=G.Modele(P%"PORTES"); R={}
for u in np.linspace(0,1,81):
    for n,k,mat,X,I in M.morceaux({"PORTE_PILOTE":u*5.3333}):
        T=X[I]/.0254; q=((T.max(1)>[16,-16,-127])&(T.min(1)<[24,2,-115.5])).all(1)
        if not q.any(): continue
        p=sem(T[q]); d,i=tr.query(p); j=d.argmin()
        if n not in R or d[j]<R[n][0]: R[n]=(round(d[j],3),round(u,2),p[j].round(2),C[i[j]].round(2),mat["name"])
for n,x in R.items(): print("%-26s %.1f mm"%(n,x[0]*25.4),x[1:])
for f in ("CABINE","COCKPIT"):
    for n,k,mat,X,I in G.Modele(P%f).morceaux():
        if "COLLI" in mat["name"] or "OCCUL" in n: continue
        T=X[I]/.0254; q=((T.max(1)>[16,-16,-127])&(T.min(1)<[24,2,-115.5])).all(1)
        if q.any(): p=sem(T[q]); d,i=tr.query(p); j=d.argmin(); print("fixe %-26s %.1f mm"%(n,d[j]*25.4),p[j].round(2),mat["name"]) if d[j]<.6 else 0
