import numpy as np, sys, json; sys.dont_write_bytecode=True
import haut, porte, bas, conges, noyau
from noyau import *
haut.tout(); porte.tout(); N=[n for n in noyau.NAPPES if n.ile=="entourage_porte"][0]; L=porte.Levre()
U=np.linspace(0,2.1,43); V=np.linspace(0,7,57); Q=N.f(U,V); X=peau(*porte.B_PP(U,0).T,0)
for i,u in enumerate(U):
    q=sad(Q[i]); k=L.place(X[i:i+1]); c=L(X[i:i+1],0)*0; r0=L.coque(X[i:i+1],1.,0)[0][0]; o=None
    H=np.stack([L.coque(X[i:i+1],r,0)[0][0] for r in np.arange(4,9.01,.1)]); T=L.coque(X[i:i+1],9.,0)[0][0]-L(X[i:i+1],9,-1.)[0]; w=T[:2]/np.linalg.norm(T[:2]); e=(q[:,:2]-H[0,:2])@w; h=(H[:,:2]-H[0,:2])@w; d=np.interp(h,e[8:],q[8:,2]); m=(h>e[16])&(h<e[-1]); g=H[:,2]-d
    print("U %.2f y %.1f"%(u,X[i,1]),"garde au-dessus de l'habillage mm min %.2f max %.2f"%((g[m].min()*25.4,g[m].max()*25.4) if m.any() else (9,9)), "r e %.2f d %.2f ; levre e %.2f d %.2f"%(e[-1],q[-1,2],h[-1],H[-1,2]))
