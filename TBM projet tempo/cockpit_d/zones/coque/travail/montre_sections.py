import numpy as np, haut, porte, conges, noyau
haut.tout(); porte.tout()
E=conges.nap("COQ_PAROI_G","entourage_porte"); P=conges.nap("COQ_PLAFOND","pb_M"); print("U ent",E.U[E.U<2.01].round(3)); print("V ent",E.V,"V pb",P.V, "U pb",P.U[P.U<2.01].round(3))
Us=np.array([0,.05,.1,.15,.2,.25,.3,.35,.4,.45,.5,.55,.6,.65,.7,.75,.8,.85,.9,.95,1,1.1,1.2,1.35,1.5,1.7,1.9]); ve=np.linspace(2,7,41); vp=np.linspace(7,1,61)
e=E.f(Us,ve); p=P.f(Us,vp[::-1])[:,::-1]
np.savez("sections_1454.npz",U=Us,e=e,p=p)
for i,u in enumerate(Us):
    S=np.r_[e[i],p[i]]; A,D=e[i,0],p[i,-1]; ch=D-A; t=ch/np.linalg.norm(ch); h=np.linalg.norm(np.cross(S-A,t),axis=1); k=h.argmax(); print("U %.2f A %s K %s (rang %d) D %s |AD| %.2f h %.2f |AK| %.2f"%(u,A.round(2),S[k].round(2),k,D.round(2),np.linalg.norm(ch),h[k],np.linalg.norm(S[k]-A)), "V pb crete %.1f"%(vp[k-41] if k>=41 else 0))
