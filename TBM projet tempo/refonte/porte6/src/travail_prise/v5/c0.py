import numpy as np,peau as K,pieces6_prise as PR
c=K.C("vitre_porte"); x=np.arange(120,620,20.); n=c.normale(x); a=np.unwrap(np.arctan2(n[:,1],n[:,0])); print([(int(u),round(float(np.degrees(v)),1)) for u,v in zip(x,a)])
m,l,xx,N=PR._ordinaire(); print(np.sort(xx).round(0)[:30], c.longueur_mm)
