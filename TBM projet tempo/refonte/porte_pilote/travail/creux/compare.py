import numpy as np, sys
exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read().replace("avion/src/fuselage","porte_pilote/travail/creux/src/fuselage"))
a,b=np.load("avant.npz"),np.load("apres.npz"); na={k[:-2] for k in a.files}; nb={k[:-2] for k in b.files}; print("noms",len(na),len(nb),na^nb)
for k in sorted(na&nb):
    A,B=a[k+"|V"],b[k+"|V"]
    if A.shape!=B.shape or np.abs(A-B).max()>1e-4 or a[k+"|T"].shape!=b[k+"|T"].shape: print("change",k,len(a[k+"|T"]),"->",len(b[k+"|T"]), "sommets deplaces", (np.abs(A-B).max(1)>1e-4).sum() if A.shape==B.shape else "-")
def ferme(k,D):
    V,T=D[k+"|V"],D[k+"|T"]; _,I=np.unique(np.round(V,4),axis=0,return_inverse=True); I=I.reshape(-1); T=I[T]; T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]; E=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); N=len(V)+1; e=E[:,0].astype(np.int64)*N+E[:,1]; r=E[:,1].astype(np.int64)*N+E[:,0]; vol=np.einsum("ij,ij->i",V[D[k+"|T"]][:,0],np.cross(V[D[k+"|T"]][:,1],V[D[k+"|T"]][:,2])).sum()/6; return (~np.isin(e,r)).sum(), len(e)-len(np.unique(e)), vol
for k in ("PP_GARNITURE_HAUT","VITRE_PILOTE_CADRE_INT"): print(k,"aretes libres, doubles, volume  avant",ferme(k,a),"apres",ferme(k,b))
# garniture : sommets d'avant absents apres
A,B=a["PP_GARNITURE_HAUT|V"],b["PP_GARNITURE_HAUT|V"]; o,R,sg=P.rep_poche(); s=set(map(tuple,np.round(A,3)+0)); t=set(map(tuple,np.round(B,3)+0)); p=np.array([x for x in s-t]); q=(p-o)@R; print("sommets d'avant disparus",len(p),"le long",q[:,0].min().round(2),q[:,0].max().round(2),"en travers",q[:,1].min().round(2),q[:,1].max().round(2)); print("faces changees : gardees", len(b["PP_GARNITURE_HAUT|T"]))
# place derriere : points de la poche (vue et coque) aux autres pieces
def dist(P_,V,T):
    X=V[T]; lo,hi=P_.min(0)-1.5,P_.max(0)+1.5; X=X[((X.max(1)>lo)&(X.min(1)<hi)).all(1)]
    if not len(X): return 9.0
    m=np.full(len(P_),9.0)
    for t in X:
        A_,B_,C_=t; e0,e1=B_-A_,C_-A_; d=P_-A_; a_,b_,c_=e0@e0,e0@e1,e1@e1; dd=a_*c_-b_*b_+1e-15; u=(c_*(d@e0)-b_*(d@e1))/dd; v=(a_*(d@e1)-b_*(d@e0))/dd; in_=(u>=0)&(v>=0)&(u+v<=1); n=np.cross(e0,e1); n/=np.linalg.norm(n)+1e-15; x=np.where(in_,np.abs(d@n),9.0)
        for p0,e in ((A_,e0),(A_,e1),(B_,C_-B_)): w=np.clip(((P_-p0)@e)/(e@e+1e-15),0,1); x=np.minimum(x,np.linalg.norm(P_-p0-w[:,None]*e,axis=1))
        m=np.minimum(m,x)
    return m
A3,G=P.anneaux_poche(); vue=(o+A3[:,4:].reshape(-1,3)@R.T); f=np.stack(np.meshgrid(np.linspace(-2.7,2.7,40),np.linspace(-.5,.3,9),indexing="ij"),-1).reshape(-1,2); f=f[P._dans(f,A3[:,-1,:2])]; vue=np.concatenate([vue,o+np.c_[f,P.fond_poche(f)]@R.T]); r=[]
for k in sorted(nb):
    if k=="PP_GARNITURE_HAUT" or not (k.startswith("PP_") or k.startswith("VITRE_P")): continue
    m=dist(vue,b[k+"|V"],b[k+"|T"]); 
    if np.min(m)<3: r.append((round(float(np.min(m)),3),k, ((vue[np.argmin(m)]-o)@R).round(2)))
for x in sorted(r,key=lambda x:x[0])[:8]: print("a la face vue de la poche :",x)
z=A3[:,0,2]-A3[:,-1,2]; print("profondeur sous le bord : max %.2f ; min %.2f ; sous le plan moyen %.2f / %.2f"%(z.max(),z.min(),P.PO_H,P.PO_H2)); print("largeur du fond",np.ptp(A3[:9,-1,1]).round(2), (A3[3,-1,1]-A3[:, -1][np.argmin(np.abs(A3[:,0,0]-A3[3,0,0])+(A3[:,0,1]<0)*9)][1]).round(2))
