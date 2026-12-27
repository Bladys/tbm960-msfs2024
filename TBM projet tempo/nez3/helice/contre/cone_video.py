# -*- coding: utf-8 -*-
"""video, face arriere : ou doivent etre les vis et le bord arriere du cone (le long de l'axe) quand la camera est calee sur la seule pale ?"""
import video_ar as V
from video_ar import *
v0=np.load("cam_ar_0.npy")
def base(v):
    p,b=v[:7],v[7]; A,B=lignes(p,b); q=proj(p,monde(K.section(23.2,30)[0][0][None],23.2,b))[0]; return np.r_[dist(BA,A),dist(BF[3:],B),(q-np.array([304.5,722]))/6.,(v[0]-np.log(1390))/.25,(b-86.1)/1.5]
def f(w,rb,lib):
    v=w[:8]; da=w[8]; av,ab=-3.17+da,-3.85+da; vv=proj(v[:7],cone(av,rb-.07,[270+w[9],270+w[10]]))-VIS; c=dist(BORD,proj(v[:7],cone(ab,rb,np.linspace(280,330,60)))); return np.r_[base(v),vv.ravel()*.7,c*.5,(w[9]-15.83)/1.,(w[10]-29.9)/1.]
for rb in (10.05,9.92,9.80):
    g=least_squares(lambda w:f(w,rb,1),np.r_[v0,-.4,15.83,29.9],loss='soft_l1',f_scale=3,max_nfev=300); w=g.x; J=np.linalg.pinv(g.jac.T@g.jac)*2*g.cost/(len(g.fun)-len(w))
    print("R cone %.2f : decalage vers l'arriere %.2f +- %.2f in -> vis a %.2f, bord a %.2f ; angles des vis %.1f %.1f ; calage %.1f ; cout %.1f ; residus vis/bord px"%(rb,w[8],np.sqrt(J[8,8]),-3.17+w[8],-3.85+w[8],w[9],w[10],w[7],g.cost),np.round(g.fun[-13:-2],1))
# meme chose avec le cone du modele tel quel
g=least_squares(lambda v: f(np.r_[v,0,15.83,29.9],10.05,0),v0,loss='soft_l1',f_scale=3,max_nfev=300); print("cone du modele tel quel : cout %.1f residus vis/bord px"%g.cost,np.round(g.fun[-13:-2],1),"calage %.1f"%g.x[7])
