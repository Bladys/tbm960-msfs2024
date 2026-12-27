import sys; sys.path[:0]=["outils","../socle"]; import degage as G, numpy as np
V,K,N,M=[],[],[],[]
for f in ("TBM960_COCKPIT_LOD0.gltf","TBM960_FUSELAGE_LOD0.gltf"): v,k,n,m=G.triangles(f); V.append(v); K.append(k+len(N)); N+=n; M+=m
V=np.vstack(V); K=np.concatenate(K); S={}
for i,(n,m) in enumerate(zip(N,M)):
    if n=="POR_013" or (n=="PORTE_PILOTE_MESH") or n.startswith("COCKPIT_COQUE"): S.setdefault((n,m),[]).append(i)
print({k:int(np.isin(K,v).sum()) for k,v in S.items()})
def rayons(T,Y,A):
    """premiere surface rencontree par un rayon horizontal partant de x=8 vers la gauche de l'avion"""
    R=np.full((len(Y),len(A)),np.nan); lo,hi=T[...,1:].min(1),T[...,1:].max(1)
    for i,y in enumerate(Y):
        for j,a in enumerate(A):
            q=np.nonzero((lo[:,0]<=y)&(hi[:,0]>=y)&(lo[:,1]<=a)&(hi[:,1]>=a))[0]
            if not len(q): continue
            P=T[q]; e1,e2=P[:,1,1:]-P[:,0,1:],P[:,2,1:]-P[:,0,1:]; d=e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]; w=np.array([y,a])-P[:,0,1:]; u=(w[:,0]*e2[:,1]-w[:,1]*e2[:,0])/np.where(np.abs(d)<1e-12,np.inf,d); v=(e1[:,0]*w[:,1]-e1[:,1]*w[:,0])/np.where(np.abs(d)<1e-12,np.inf,d); g=(u>=0)&(v>=0)&(u+v<=1)&(np.abs(d)>1e-12)
            if g.any(): x=P[g,0,0]+u[g]*(P[g,1,0]-P[g,0,0])+v[g]*(P[g,2,0]-P[g,0,0]); x=x[x>8]; R[i,j]=x.min() if len(x) else np.nan
    return R
Y=np.arange(30,-16,-3.); A=np.arange(-156,-108,4.)
for k,v in S.items():
    if k[0]=="COCKPIT_COQUE" and k[1]!="CKP_COQUE": continue
    R=rayons(V[np.isin(K,v)],Y,A); print(k); print("   a "+" ".join("%6.0f"%a for a in A)); [print("y%4.0f "%y+" ".join("%6.1f"%x if x==x else "     ." for x in r)) for y,r in zip(Y,R)]
