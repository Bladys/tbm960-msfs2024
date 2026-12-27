import sys, numpy as np, math
from unittest.mock import MagicMock
src=sys.argv[1]
for m in ("bpy","bmesh","mathutils","mathutils.geometry","mathutils.bvhtree"): sys.modules[m]=MagicMock()
sys.dont_write_bytecode=True; sys.path[:0]=[src]
import tolerie as T, pieces_fus_vitrage as V, cotes_fuselage as F, surface_fuselage as S
np.set_printoptions(precision=2,suppress=True,linewidth=200)
K,C,U,P,Cb,Ch,xm=V._pb(); LU=T.longueur(U,False); W=T._dehors(U,False); W=W if (W[len(W)//2]@[-1,0])>0 else -W; norme=V.repere_pb(LU,P); m=norme(LU)
print("xm(a) demi-largeur exterieure du montant :",[(a,round(float(xm(a)),2)) for a in (-98.5,-102,-106,-110,-114,-118,-120.5)], "ab,ah",Cb[2],Ch[2])
eL=np.interp(m,V.LEVRE_PB[:,0],V.LEVRE_PB[:,1])
prol=V.prolonge; e_=lambda g:U[g]+eL[g][:,None]*W[g]
M=np.array([-1,1]); hb,co,hh=prol(e_(np.nonzero(m<=26)[0]))[1:],prol(e_(np.nonzero((m>=28)&(m<=48.3))[0])),prol(e_(np.nonzero(m>=57.4)[0]))[:-1]
lig=[hb,hb*M,co,co*M,hh,hh*M,np.array([hb[0],hb[0]*M]),np.array([hh[-1],hh[-1]*M])]; ce=np.array([0.0,-111.0]); t=np.linspace(0,2*math.pi,721)[:-1]; lev,_=V.vers(ce,ce+np.stack([np.cos(t),np.sin(t)],1),lig); lev=V.lisse_boucle(lev,.45)
for s in (47.6,48.1,56.8,57.0,57.4,58,58.6,59.1,60,60.9,61.8,62.9,64.1,65.6,67.4,70,73): b,_=V.vers(ce,V.sur(U,LU,np.interp([s],m,LU)),[np.r_[lev,lev[:1]]]); v=[np.interp(s,V.COIN_PB[:,0],V.COIN_PB[:,k]) for k in (1,2)]; print(s,"bord du verre",V.sur(U,LU,np.interp([s],m,LU))[0],"levre courante",b[0],"biais releve",np.array(v),"ecart",b[0]-v)
x=np.linspace(0,25.6,33); a=[float(q) for q in S.a_couture(np.linspace(0,1.29,30))]; tt=np.linspace(0,1.29,30); k=V.K0.de_theta(np.stack([tt,np.array(a)],1)); d=np.diff(k,axis=0); g=np.degrees(np.arctan2(d[:,1],d[:,0])); print("couture : direction tous les",np.round(np.degrees(tt[1]),1),"deg :",np.round(g,1).tolist()); H=V.K0.point(k); print("x :",np.round(H[:,0],1).tolist())
