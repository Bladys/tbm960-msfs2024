import sys, numpy as np, pickle
T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/exterieur/travail",T+"refonte/porte6/src"]
from rendu import Scene; import peau as K
S=Scene(["FUSELAGE","EMPENNAGE","PORTES","CABINE","COCKPIT","TABLETTE"],{},livree=None,niveau=0,dossier=T+"cockpit_d/integration/final/projet/model")
P=np.asarray(S.P); print(P.shape); D=[]
for i,p in enumerate(S.pieces):
    t=P[S.M==i].reshape(-1,3)/.0254
    if not len(t): continue
    g=(t[:,2]>-172)&(t[:,2]<-108)&(np.abs(t[:,0])>8)
    if not g.any(): continue
    v=np.unique(t[g].round(2),axis=0)
    if len(v)>6000: v=v[::len(v)//6000+1]
    q,e=K.vers_carte(v); D.append((i,p["module"],p["noeud"],p["mat"],v,q,e))
pickle.dump(D,open(T+"refonte/porte6/src/travail_porte/voisins.pkl","wb"))
for i,mo,n,m,v,q,e in D:
    k=(e>-25)&(e<60)
    if k.sum()<3 : continue
    w=v[k]; print(i,mo,n,m[7:] if m.startswith("TBM960") else m,"n",k.sum(),"x",w[:,0].min().round(1),w[:,0].max().round(1),"y",w[:,1].min().round(1),w[:,1].max().round(1),"a",w[:,2].min().round(1),w[:,2].max().round(1),"e",e[k].min().round(),e[k].max().round(),"devant",int((e>0).sum()),"/",len(e))
