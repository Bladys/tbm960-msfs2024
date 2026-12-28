import sys; sys.path[:0]=["refonte/porte6/src"]; import numpy as np, peau as K, pieces6_fente as PF, pieces6_prise as PR
d=K.C("vitre_droite"); e,_=K.decoupe("poste_haut_d",1.5,5.0); e=K.C(e) if isinstance(e,str) else e
for l in range(1300,2000,50): q=d.a(np.array([float(l)])); print("l %d y %.1f a %.1f bord panneau %.0f"%(l,K.point(q)[0,1],K.point(q)[0,2],-e.proche(q)[1][0]),end=" | ")
m,l,x,n=PR._ordinaire(-1); G=m.V.reshape(12,n+1,3); s=np.linalg.norm(np.diff(G,axis=0),axis=2).sum(0)*25.4; print()
for v in range(1300,2000,100): k=np.abs(x-v).argmin(); print("x",v,"largeur %.0f"%s[k],end=" | ")
