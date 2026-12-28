import sys, numpy as np
sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage"]
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
for src in sys.argv[1:] or ["neuf"]:
    d=np.load("refonte/retours_copie8/porte/%s.npz"%src); no=d["noms"].astype(str); mt=d["mats"].astype(str); k=d["O"]==list(no).index("PP_FERRURES_PORTE"); P=d["P"][k].astype(float); T=mt[d["T"][k]]
    q=np.round(P.reshape(-1,3),4); u,iv=np.unique(q,axis=0,return_inverse=True); iv=iv.reshape(-1,3); n=len(u); E=np.r_[iv[:,:2],iv[:,1:]]; c=connected_components(coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(n,n)))[1]; ct=c[iv[:,0]]
    h=d["O"]==list(no).index("PP_GARNITURE_HAUT"); H=d["P"][h].astype(float); G=np.cross(H[:,1]-H[:,0],H[:,2]-H[:,0]); G/=np.linalg.norm(G,axis=1)[:,None]+1e-12
    def dehors(X):     # distance signee (mm) au triangle de garniture le plus proche (centre), > 0 = cote cabine
        r=[]
        for x in X:
            v=x-H[:,0]; dn=(v*G).sum(1); pj=x-G*dn[:,None]; a,b,cc=H[:,0],H[:,1],H[:,2]; s1=(np.cross(b-a,pj-a)*G).sum(1)>=-1e-6; s2=(np.cross(cc-b,pj-b)*G).sum(1)>=-1e-6; s3=(np.cross(a-cc,pj-cc)*G).sum(1)>=-1e-6; i=np.flatnonzero(s1&s2&s3&(abs(dn)<1.2)); r.append(dn[i[np.argmin(abs(dn[i]))]]*25.4 if len(i) else np.nan)
        return np.array(r)
    print(src,"morceaux",c.max()+1)
    for j in range(c.max()+1):
        X=u[c==j]; s=dehors(X)
        if np.nanmax(np.r_[s,-99])>-1.0: i=np.nanargmax(s); print("  morceau",j,T[ct==j][0],"de",X.min(0).round(2),"a",X.max(0).round(2),"sommets",len(X),"depasse de %.1f mm en"%s[i],X[i].round(2))
