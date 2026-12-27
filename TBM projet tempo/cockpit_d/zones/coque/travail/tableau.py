import numpy as np, haut, porte, conges, noyau, json
haut.tout(); g0=conges.nap("COQ_PLAFOND","pb"); porte.tout(); P=conges.nap("COQ_PLAFOND","pb_M"); V=np.array([1,2,2.5,3,3.5,3.7,4,4.5,5,5.5,6]); U=np.array([.5,.6,.65,.7,.75,.8,.85,.9,1.0,1.2]); a=P.f(U,V); b=g0.f(U,V)*[-1,1,1]
for i,u in enumerate(U): print("U",u); print("  neuf",a[i].round(2).tolist()); print("  av  ",b[i].round(2).tolist())
