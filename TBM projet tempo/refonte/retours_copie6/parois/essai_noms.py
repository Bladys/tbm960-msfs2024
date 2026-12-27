# essai_noms.py : l'integration reconnait-elle le tour neuf (garde entier) et les pieces a retirer ? inventaire semis6 avec le tour neuf, comme semis6.py le fera apres la reunion
import sys,numpy as np; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T+"cockpit_d/integration/outils"); import os; os.environ["TBM960_COPIE"]="final"
import cabine as C; Q=T+"refonte/retours_copie6/parois/v/"; z=np.load(Q+"pb_neuf.npz"); old=np.load(Q+"pb.npz"); E={k:v for k,v in np.load(C.SEMIS6+".npz").items()}; X=[];TT=[];L=[]; b=0
def aj(n,V,t):
    global b
    X.append(V); TT.append(t+b); L.extend([n]*len(t)); b+=len(V)
s=z["P"][:,0,0]>0
for n,k in (("PP6_PARE_BRISE_G",s),("PP6_PARE_BRISE_D",~s)):
    V,i=np.unique(np.round(z["P"][k].reshape(-1,3),4),axis=0,return_inverse=True); t=i.reshape(-1,3); E[n+"|v"]=V.astype(np.float32); E[n+"|t"]=t; aj(n,V,t)
for n in ("VITRE_PB_MONTANT_INT","VITRE_PB_CADRE_INT","VITRE_PB_DEGIVRAGE"): aj(n,old["fus/"+n+"|v"],old["fus/"+n+"|t"])
np.savez(Q+"semis_essai.npz",**E); C.SEMIS6=Q+"semis_essai"; X=np.vstack(X); TT=np.vstack(TT); L=np.array(L); r=C.pieces(np.c_[X,X],TT)
for n in np.unique(L): print(n,{k:int(c) for k,c in zip(*np.unique(r[L==n],return_counts=True))}, "entiere" if n in C.ENTIERES else "retiree" if n in C.TOURS else "")
