import sys, numpy as np; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/exterieur/travail",T+"refonte/porte6/src"]; sys.argv=sys.argv[:1]
from rendu import Modele; import peau as K
c=K.C("porte_cabine"); X=[];N=[]
d=Modele(T+"cockpit_d/integration/final/projet/model/TBM960_PORTES_LOD0.gltf")
for n,(i,k),ma,P,I in d.morceaux(None):
    if n!="PORTES_MESH": continue
    P=(np.asarray(P)/.0254)[np.asarray(I).reshape(-1,3)]; g=(P[:,:,0].min(1)>8)&(P[:,:,0].max(1)<17.5)&(P[:,:,1].min(1)>26)&(P[:,:,2].min(1)<-193)&(P[:,:,2].max(1)>-245); P=P[g]; X.append(P.reshape(-1,3)); N+=[ma["name"][7:]]*(3*len(P))
X=np.concatenate(X); N=np.array(N); q,e=K.vers_carte(X); l,t=c.proche(q)
for m in sorted(set(N)):
    for a in (-201,-210,-218,-226,-234): g=(N==m)&(abs(X[:,2]-a)<4)&(e>-30)&(t>-30); print(m,a,g.sum(), [(round(float(u)),round(float(v),1)) for u,v in sorted(zip(t[g],e[g]))][::max(1,g.sum()//12)])
