"""contour dehors de la collerette de la boite du tuyau de masque (SIE_023), dans la carte : quatre cotes droits et rayons des coins"""
import os,sys,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import cab_faux; from cab_faux import T
import numpy as np, peau as K
from scipy.spatial import ConvexHull
Z=np.load(T+"refonte/porte6/essai_montage/avant.npz"); P=Z["P"]/.0254; meta=json.loads(str(Z["meta"]))
X=np.concatenate([P[p["deb"]:p["deb"]+p["n"]] for p in meta if p["noeud"]=="SIE_023_02"]).reshape(-1,3); q,e=K.vers_carte(X); m=q[:,1]<-156; X,q,e=X[m],q[m],e[m]
o=q[e>-8]; H=o[ConvexHull(o).vertices]; d=np.roll(H,-1,0)-H; l=np.linalg.norm(d,axis=1); print("hull",len(H)); i=np.argsort(-l)[:4]; i.sort()
for a in i: print("cote",H[a].round(3),(H[a]+d[a]).round(3),round(l[a],2))
L=[(H[a],d[a]/l[a]) for a in i]; C=[]
for (a,u),(b,v) in zip(L,L[1:]+L[:1]): t=np.linalg.solve(np.stack([u,-v],1),b-a); C.append(a+u*t[0])
C=np.array(C); print("coins",C.round(3).tolist())
from pieces6_cabine import _polygone
for R in (.3,.4,.5,.6,.7):
    c=K.Courbe(_polygone(C,[R]*4),True); print(R,"ecart collerette/contour mm",c.proche(H)[1].min().round(2),c.proche(H)[1].max().round(2))
print("epaisseur S-peau : boite",K.epaisseur(C).round(0),"coupe",K.epaisseur(K.C("masque_g").q[::20]).min().round(0)); print("boite e",e.min().round(1),"fond ; largeur au fond",q[e<-40].min(0).round(2),q[e<-40].max(0).round(2))
c=K.Courbe(_polygone(C,[.45]*4),True).decale(1.0); print("vers F1 mm", K.C("F1").proche(c.q)[1].min().round(1), "vers coupe",K.C("masque_g").proche(c.q)[1].min().round(1))
