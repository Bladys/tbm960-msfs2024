import haut as H, noyau, numpy as np
H.plafond_bloc(); N=noyau.NAPPES[0]
P=N.P; print(P.shape); 
for i in range(P.shape[0]): print(i, " | ".join("%6.2f %6.2f %7.2f"%tuple(P[i,j]) for j in range(P.shape[1])))
