import sys, numpy as np, haut, bas, porte, conges, noyau
haut.tout(); bas.tout(); porte.tout(); conges.tout()
for no,il,v0 in (("COQ_PAROI_D","vitre_d",6),("COQ_PAROI_G","entourage_porte",2),("COQ_PLAFOND","pb",2)):
    n=conges.nap(no,il); U=n.stations(True)[0]; U=U[U<=2.0]; V=np.linspace(v0,n.V[-1],int((n.V[-1]-v0)*12)+1); P=n.f(U,V); D=np.diff(P,axis=1); L=np.linalg.norm(D,axis=2); T=D/np.maximum(L,1e-9)[...,None]; ang=np.degrees(np.arccos(np.clip((T[:,1:]*T[:,:-1]).sum(2),-1,1))); ang[(L[:,1:]<1e-4)|(L[:,:-1]<1e-4)]=0; i,j=np.unravel_index(np.argsort(-ang,axis=None)[:4000],ang.shape); m=ang.max(1)
    # retournement : normale qui change de sens
    N=np.cross(P[1:,:-1]-P[:-1,:-1],P[:-1,1:]-P[:-1,:-1]); N/=np.maximum(np.linalg.norm(N,axis=2),1e-9)[...,None]; dn=np.degrees(np.arccos(np.clip((N[:,1:]*N[:,:-1]).sum(2),-1,1))); dnu=np.degrees(np.arccos(np.clip((N[1:]*N[:-1]).sum(2),-1,1)))
    print(il,"angle max le long de V", " ".join("%.2f:%.0f@%.1f"%(U[k],m[k],V[ang[k].argmax()+1]) for k in range(0,len(U),3))); print("   mailles retournees (V)",(dn>80).sum(),"(U)",(dnu>80).sum(), "u", np.unique(U[np.nonzero(dn>80)[0]].round(2))[:30])
