"""ce qui passe devant ou a travers les parois neuves : sieges, meubles, porte, poste.   e = profondeur en mm d'un point derriere S (negatif)"""
import sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T+"refonte/porte6/src/travail"); import cab_vue, numpy as np, peau as K
S=cab_vue.charge(mods=("cale_meubles",)); P=S.P/.0254; c=P.mean(1); f=lambda k:np.array([str(p[k]) for p in S.pieces],object)[S.M]; mat,no,md=f("mat"),f("noeud"),f("module")
g=(c[:,2]<-152)&(c[:,2]>-242)&(np.abs(c[:,0])<25)&(c[:,1]>-15.5)&(c[:,1]<33); P,mat,no,md=P[g],mat[g],no[g],md[g]; V=P.reshape(-1,3); q,e=K.vers_carte(V); e=e.reshape(-1,3); q=q.reshape(-1,3,2)
tr=(e.min(1)<-2)&(e.max(1)>1)&(md!="FUSELAGE")
ouv=np.zeros(len(P),bool); qc=q.mean(1)
for h in ("F1","F2","F3","R1","R2","R3","R4","porte_cabine","boite_masque_g","boite_masque_d","masque_g","masque_d"): ouv|=K.dans(qc,K.C(h).q)
tr&=~ouv
import collections
for k,n in collections.Counter(zip(md[tr],no[tr],mat[tr])).most_common(30): m=tr&(no==k[1])&(mat==k[2]); print(k,n,"y %.1f..%.1f a %.1f..%.1f  e %.0f..%.0f"%(P[m][:,:,1].min(),P[m][:,:,1].max(),P[m][:,:,2].min(),P[m][:,:,2].max(),e[m].min(),e[m].max()))
s=np.array(["SIEGES" in m for m in mat])|np.array([n.startswith("SIE_") for n in no]); print("sieges : e min",e[s&~ouv].min().round(1),"points derriere S",int((e[s&~ouv]<0).sum()), "face vue du cuir bas la plus proche", np.percentile(e[s],[0,1]).round(1))
for n,m in (("sieges passagers et ceintures",np.array(["SIEGES" in x and d=="CABINE" for x,d in zip(mat,md)])),("sieges pilotes",np.array([n.startswith("SIE_") and not n.startswith(("SIE_016","SIE_017","SIE_018","SIE_019","SIE_020","SIE_021","SIE_022","SIE_023")) for n in no]))):
    m=m&(P[:,:,2].max(1)<-152); 
    if m.any(): i=np.unravel_index(np.argmin(np.where(m[:,None],e,1e9)),e.shape); print(n,"plus proche de S : e",e[i].round(1),"mm en",P[i].round(1),"| derriere S",int((e[m]<0).sum()),"| x<=21.5 bord tablette y 8..10 : |x| max",np.abs(P[m][:,:,0][(P[m][:,:,1]>8)&(P[m][:,:,1]<10)]).max(initial=0).round(2))
