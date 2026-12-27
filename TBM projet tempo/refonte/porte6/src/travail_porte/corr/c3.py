from com import *
D={n:K.Maille(*v) for n,v in pickle.load(open(C+"mailles.pkl","rb")).items() if n in("PP6_MONTANT_D","PP6_PAROI_BASSE_D")}
r=K.controle_joint(D["PP6_MONTANT_D"],D["PP6_PAROI_BASSE_D"],"ceinture_d",10.); j=r["jeu"]; b=np.isfinite(j)&(abs(j-1.5)>.2); print(np.c_[K.point(r["q"])[b],j[b],r["marche"][b]].round(2).tolist()); g=np.isfinite(j); print("extremites",K.point(r["q"])[g][[0,-1]].round(1).tolist())
