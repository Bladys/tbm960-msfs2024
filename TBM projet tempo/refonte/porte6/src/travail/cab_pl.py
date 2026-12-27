"""joint entre le plafond neuf du poste (src/poste/coque/travail/plafond_maille.npz) et celui de la cabine ; garnitures laterales comprises"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import cab_faux; from cab_faux import T
import numpy as np, peau as K, pieces6_cabine as C
z=np.load(T+"refonte/porte6/src/poste/coque/travail/plafond_maille.npz"); P,N,n=z["P"],z["N"],z["T"]; d=np.r_[0,np.cumsum(n)[:-1]]
F=np.concatenate([np.stack([d[n>i+1],d[n>i+1]+i,d[n>i+1]+i+1,np.full((n>i+1).sum(),-1)],1) for i in range(1,n.max()-1)]); c=P[F[:,:3]].mean(1); F=F[c[:,2]<-150]; po=K.Maille(P,N,F,np.zeros((len(P),2)),["face"]*len(F))
print("poste : a min",P[:,2].min().round(3),"x",P[P[:,2]<-168][:,0].min().round(2),P[P[:,2]<-168][:,0].max().round(2))
pl=C.geo_plafond()[0][0]
def d_(n_,A,B,c):
    r=K.controle_joint(A,B,c); g=np.isfinite(r["jeu"])&np.isfinite(r["marche"]); print(n_,"mesures",int(g.sum()),"jeu",np.nanmin(r["jeu"]).round(2),np.nanmedian(r["jeu"]).round(2),np.nanmax(r["jeu"]).round(2),"marche max",np.nanmax(np.abs(r["marche"][g])).round(3),"hors +-0,5 en",r["q"][np.abs(r["jeu"]-1.5)>.5].round(1).tolist()[:5])
d_("joint_plafond",po,pl,"joint_plafond"); d_("plafond_g, cote poste",po,C.geo_haut(1)[0][0],"plafond_g"); d_("plafond_d, cote poste",po,C.geo_haut(-1)[0][0],"plafond_d")
