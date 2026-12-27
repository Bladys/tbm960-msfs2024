# profondeur sous la face, pres du coin : croit-elle partout du bord de l'ouverture vers la glace, sans bosse ni creux ?
import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src")
import numpy as np, peau as K, pieces6_prise as PR, pieces6_fente as PF
for c in(1,-1):
    m,l,x,n=PR._ordinaire(c); L=K.C("vitre_porte" if c>0 else "vitre_droite").longueur_mm; d=(x-PF.CENTRE[c]+L/2)%L-L/2; k=np.flatnonzero(abs(d)<130); k=k[np.argsort(d[k])]
    G=m.V.reshape(12,n+1,3)[:,k]; e=-K.vers_carte(G.reshape(-1,3))[1].reshape(12,-1); print("cote",c,"plus petit pas de profondeur le long d'une coupe (mm)",np.diff(e,axis=0).min().round(3)); N=m.N.reshape(12,n+1,3)[:,k]; T=(l[1]-l[0])
    # changement de sens de la profondeur a rang fixe le long du contour
    for j in(3,5,7): v=e[j]; s=np.sign(np.diff(v)); print("  rang",j,"prof",v.min().round(1),v.max().round(1),"changements de sens",int((np.diff(s[s!=0])!=0).sum()))
