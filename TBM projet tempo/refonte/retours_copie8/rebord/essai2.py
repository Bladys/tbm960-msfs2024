import sys; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage"]
import numpy as np, peau as K, pieces6_porte as PO, pieces6_prise as PR, pieces6_fente as PF
m,l,x,n=PR._ordinaire(1); L0=K.C("vitre_porte").longueur_mm; X=PF.CENTRE_F[1]+(x-PF.CENTRE_F[1]+L0/2)%L0-L0/2; ic=int(np.argmin(abs(X-PF.CENTRE_F[1]))); lc=float(np.interp(PF.CENTRE_F[1],X[ic-10:ic+10],l[ic-10:ic+10])); G=m.V.reshape(12,n+1,3)
# abscisse le long de l'axe de la fente, a B_F mm du joint, sur chaque colonne
Q=[]
for i in range(ic-28,ic+20): g=G[::-1,i]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(g,axis=0),axis=1))]*25.4; Q.append([np.interp(PF.B_F,s,g[:,k]) for k in range(3)])
Q=np.array(Q); A=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]*25.4; A-=np.interp(PF.CENTRE_F[1],X[ic-28:ic+20],A)
print([(round(float(a)),round(float(b+L0 if b<0 else b))) for a,b in zip(A,X[ic-28:ic+20])])
