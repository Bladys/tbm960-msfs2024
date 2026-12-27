# fente capot / menton au LOD3 et LOD4 : largeur de ciel visible de profil, et triangles inverses, avec position
from gl import *
for l in (3,4):
    for p in G('CAPOT',l).prims({}):
        P,I,N=p['P'],p['I'],p['N'];n=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);a=np.linalg.norm(n,axis=1)/2;m=N[I].mean(1);k=(np.einsum('ij,ij->i',n,m)<0)&(a>1e-7)
        if k.any(): c=P[I[k]].mean(1)*39.37;print('CAPOT LOD',l,p['noeud'],p['mat'],'inverses',k.sum(),'/',len(I),'aire m2 %.4f'%a[k].sum(),'boite in',np.round(c.min(0),0),np.round(c.max(0),0))
