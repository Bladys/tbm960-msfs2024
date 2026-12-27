import sys; sys.dont_write_bytecode=True
import numpy as np
import haut, bas, porte, conges, noyau
from noyau import *
haut.tout(); bas.tout(); porte.tout()
eg=conges.nap("COQ_PAROI_G","entourage_porte"); pm=conges.nap("COQ_PLAFOND","pb_M"); L=porte.Levre()
U=np.array([0,.05,.1,.15,.2,.25,.3,.35,.4,.45,.5,.6,.8,1.0,1.3,1.7,2.0,8.2,8.4,8.6,8.8,8.95])
T=L(eg.f(U,np.array([0.]))[:,0],9)      # bord de la levre (s,a,d) retrouve depuis le rang 0
P=eg.f(U,np.array([0.,2,3,4,5,6,7])); S=np.stack([sad(P[:,j]) for j in range(7)],1)
print("  U    levre d   | distance au bord de levre dans la carte (s,a), et profondeur, des rangs 2 3 4 5 6 7 | pb_M V 6.5 6 5.5 5")
if True:
    for i,u in enumerate(U):
        r=[]; 
        w=S[i,1,:2]-S[i,0,:2]; w=w/np.linalg.norm(w)
        r=["%5.2f/%5.2f"%((S[i,j,:2]-T[i,:2])@w,S[i,j,2]) for j in range(1,7)]
        q=[]
        if u<=2: 
            Q=sad(pm.f(np.array([u]),np.array([6.5,6,5.5,5]))[0]); q=["%5.2f/%5.2f"%((x[:2]-T[i,:2])@w,x[2]) for x in Q]
        print("%.2f  %6.2f | %s | %s"%(u,T[i,2]," ".join(r)," ".join(q)))
