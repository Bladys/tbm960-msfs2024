import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import cab_faux; from cab_faux import T
import numpy as np, peau as K, pieces6_cabine as C, mouv_fus_vitrage as MV
Z=np.load(T+"refonte/porte6/atelier_cabine/forme_cabine_parois.npz"); import json; L=json.loads(str(Z["K"])); no=np.array([k["noeud"] for k in L])[Z["I"]]
def mord(P,c,jeu,A,t_):
    q,e=K.vers_carte(P); d=c.proche(q)[1]; g=(e<-.3)&(e>-7)&(d>jeu); return (float((d[g]-jeu).max()),int(g.sum()),q[g][np.argmax(d[g])].round(1).tolist(),float(e[g][np.argmax(d[g])].round(1))) if g.any() else None
c=K.C("issue"); tab=lambda a:K._y_ceinture(a)
for n in ("ISSUE_GARNITURE","ISSUE_REBORD_CUIR","ISSUE_REBORD","VITRE_HUBLOT_CADRE_R2","HUBLOT_JOINTS_R2"):
    P=np.unique(Z["P"][no==n].reshape(-1,3),axis=0)/.0254
    if n!="ISSUE_REBORD": q,e=K.vers_carte(P); P=P[e>-7.5]
    R=[]
    for x in np.r_[np.linspace(0,.2,21),np.linspace(.22,1,40)]:
        M=MV.pose(None,dict(issue=float(x)))["ISSUE"]; Q=P@M[:3,:3].T+M[:3,3]
        if n=="ISSUE_REBORD":
            CH=np.array([(-193.15,19.40),(-192.33,19.45)]); ME=C._meubles(); CH=np.array(sorted([(-192.33,19.45)]+list(ME.CH_D))); Q=np.concatenate([Q*(1-w)+np.roll(Q,1,0)*w for w in (0,.5)]) if False else Q
            y=np.array([K._y_ceinture(v)-.02 for v in Q[:,2]]); av=(Q[:,2]>-172.568)&(Q[:,0]<-21.35); ar=(Q[:,2]<-192.339)&(-Q[:,0]>np.interp(Q[:,2],CH[:,0],CH[:,1])); g=(av|ar)&(Q[:,1]<y)&(Q[:,1]>y-.70)
            if g.any(): R.append((round(float(x),3),round(float(np.where(av,Q[:,2]+172.568,-192.339-Q[:,2])[g].max()*25.4),1),Q[g][0].round(2).tolist()))
            continue
        r=mord(Q,c,2.0,None,None)
        if r: R.append((round(float(x),3),)+r)
    print(n,"->",max(R,key=lambda r:r[1]) if R else "aucun contact avec la garniture fixe", len(R))
# porte de cabine : le haut de sa garniture contre le bord neuf
from rendu import Modele
d=Modele(T+"cockpit_d/integration/final/projet/model/TBM960_PORTES_LOD0.gltf"); X=np.concatenate([np.asarray(P)/.0254 for n,(i,k),ma,P,I in d.morceaux(None) if n.startswith("PORTE_CABINE")]); X=X[(X[:,1]>24)&(X[:,0]>0)]; q,e=K.vers_carte(X); X=X[e>-25]; c=K.C("porte_cabine"); b=C.bord_porte_cabine(); R=[]
for t in np.r_[np.linspace(0,.2,21),np.linspace(.25,1,16)]:
    Q=K.ouvre(X,t,"PORTE_CABINE"); q,e=K.vers_carte(Q); g=(e<0)&(e>-7)&(np.abs(q[:,0])<30)&(q[:,0]>5); dd=b.proche(q)[1]-.75; h=g&(dd>0)&(np.abs(q[:,1]+218)<21.3)
    if h.any(): i=np.argmax(np.where(h,dd,-1)); R.append((round(float(t),3),round(float(dd[i]),1),q[i].round(1).tolist(),round(float(e[i]),1)))
print("porte de cabine, haut :",max(R,key=lambda r:r[1]) if R else "aucun contact",R[:4])
