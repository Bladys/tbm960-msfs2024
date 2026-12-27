# -*- coding: utf-8 -*-
"""chiffres du rapport : trait et vis du bout externe contre N755JG, vis contre DGA, course du bord de fuite"""
import sys; sys.dont_write_bytecode=True; sys.path[:0]=["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun","C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import chemin, file_attente, numpy as np, cotes_aile as G, pieces_aile_volet as V
SU=V.SU; M=G.tourne_volet(34.); S=np.array([26,42,58,74,90,106,122,138,154,170,186,202,218,234,250,266.]); ph=np.array([17.5,16,16,15,14.5,14.5,13.5,13.5,14,14,14,12.5,12,12.5,11,9.5])
w=2.5+3.0*np.clip((S-30)/200,0,1); mo=np.array([V._lame(s) for s in S])+w/2; e=mo-ph; print("trait : modele - photo (mm)",e.round(1),"moyenne",e.mean().round(1),"moyenne absolue",abs(e).mean().round(1),"maxi",abs(e).max().round(1))
c=np.load("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/volet/cam_n755.npz")["c"]
def rot(v): t=np.linalg.norm(v); k=v/max(t,1e-12); K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def proj(X): R=rot(c[3:6]); q=(X-c[:3])@R.T; f=np.exp(c[6]); return np.stack([952+c[7]+f*q[:,0]/q[:,2],510+c[8]+f*q[:,1]/q[:,2]],1)
q=proj(G.applique(M,V.vers_h([[s,SU.bas(s,V.VE)+d,V.T_E] for s,d in V.VIS_E]))); p=np.array([(1600,166),(1662.5,231.5)]); print("vis E, N755JG (px, 1,03 px/mm) modele",q.round(1).tolist(),"photo",p.tolist(),"ecart",(q-p).round(1).tolist(),np.linalg.norm(q-p,axis=1).round(1))
for x,n in ((32.6,"interieur"),(200.0,"exterieur")):
    a=float(G.a_bf(x)); X=G.P3(x,float(G.y_haut(x,a)),a); Y=G.applique(M,X[None])[0]; print("bord de fuite",n,"recul %.0f mm descente %.0f mm"%((Y[2]-X[2])*25.4,(Y[1]-X[1])*25.4))
print("bosse",np.round(SU.bosse,1),"T0",{k:round(v,1) for k,v in V.T0.items()})
