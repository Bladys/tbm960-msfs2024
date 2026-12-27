# -*- coding: utf-8 -*-
"""video, face arriere : par tranche de rayon, vrillage a ajouter pour que les deux bords du modele passent par les bords releves (camera fixe) ; sensibilite de la vue"""
import video_ar as V
from video_ar import *
v=np.load("cam_ar_0.npy"); p,b=v[:7],v[7]
def sections(dfun):
    S=[]
    for r in RR:
        ex,inn=K.section(r,30); d=np.radians(dfun(r)); c,s=np.cos(d),np.sin(d); M=np.array([[c,s],[-s,c]]); S.append((ex@M,inn@M))
    return S
def ecarts(dfun):
    V.SEC=sections(dfun); A,B=V.lignes(p,b); return dist(BA,A),dist(BF,B),A,B
eA0,eB0,A0,B0=ecarts(lambda r:0.)
eA5,eB5,_,_=ecarts(lambda r:5.)
# rayon de chaque point releve = rayon du modele le plus proche
def rayon(P,L): i=((P[:,None]-L)**2).sum(2).argmin(1); return RR[i]
rA,rB=rayon(BA,A0),rayon(BF,B0); ppi=np.linalg.norm(proj(p,monde([[0,0]],20,b))-proj(p,monde([[0,0]],21,b)))
print("pixels par pouce (R20) %.1f"%ppi)
print("bord BA : R, ecart px, sensibilite px/deg"); 
for r,e,s in zip(rA,eA0,(eA5-eA0)/5):
    if r<24: print("  R%4.1f %+5.1f %+5.2f"%(r,e,s),end="")
print("\nbord BF : R, ecart px, sensibilite px/deg")
for r,e,s in zip(rB,eB0,(eB5-eB0)/5):
    if r<24: print("  R%4.1f %+5.1f %+5.2f"%(r,e,s),end="")
print()
# profil de vrillage libre : noeuds R 10,12,14,17,20 (0 au-dela), camera rejointe
kn=np.array([10,12,14,17,20,24.]); 
def f(w):
    df=lambda r: np.interp(r,kn,np.r_[w[8:13],0.]); V.SEC=sections(df); e=V.res(w[:8]); q=proj(w[:7],monde(sections(df)[int(np.abs(RR-23.2).argmin())][0][0][None],23.2,w[7]))[0]; return np.r_[e,(q-np.array([304.5,722]))/6.,w[8:13]/12.]
g=least_squares(f,np.r_[v[:8],np.zeros(5)],loss='soft_l1',f_scale=3,max_nfev=200); w=g.x
print("vrillage a ajouter aux rayons",kn[:5],":",np.round(w[8:13],1)," calage %.1f"%w[7],"cout %.1f (modele seul 87.6)"%g.cost)
J=np.linalg.inv(g.jac.T@g.jac)*2*g.cost/max(1,len(g.fun)-len(w)); print("incertitude 1 sigma :",np.round(np.sqrt(np.diag(J))[8:13],1))
