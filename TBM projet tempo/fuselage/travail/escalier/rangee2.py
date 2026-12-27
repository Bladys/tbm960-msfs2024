# -*- coding: utf-8 -*-
"""camera de l'image 11:40 (escalier releve, rampe rangee) calee sur l'escalier du modele, puis lecture de la rampe dans le plan a = -196,75"""
import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import numpy as np, mouv_fus_escalier as K
from scipy.optimize import least_squares
D=np.array([.857,.515]); O=np.array([11.87,-15.12])+.10*D+.06*np.array([.515,-.857]); up=np.array([-.515,.857]); up=up if up[1]>0 else -up
def loc(p,g="ESCALIER"): return (K.FERME[g]@np.r_[p,1])[:3]
ctr=lambda w,h,z=0: loc(np.r_[O+h*up+z*D,-w])
obj=[("trou av",ctr(-4.19,2.13),(222,406),1),("trou mi",ctr(0,2.13),(297,411),1),("trou ar",ctr(4.05,2.13),(383,423),1),
     ("coin bas av",ctr(-7.3,0),(153,336),3),("coin haut av",ctr(-7.3,4.02),(168,470),4),("coin haut ar",ctr(7.3,4.02),(478,522),3),("coin bas ar",ctr(7.3,0),(476,352),4),
     ("galet",loc((14.25,-17.0,-8.1)),(433,245),3)]
obj+=[("nez bas av",loc((22.78,-19.2,6.4),"ESC_MARCHE_BAS"),(222,533),3),("nez bas ar",loc((22.78,-19.2,-6.4),"ESC_MARCHE_BAS"),(452,590),3),
     ("nez mi av",loc((13.30,-9.3,6.4),"ESC_MARCHE_MI"),(240,745),4),("nez mi ar",loc((13.30,-9.3,-6.4),"ESC_MARCHE_MI"),(445,812),4),("E av",loc((16.0,-14.71,7.6)),(160,245),6),("E ar",loc((15.45,-15.4,-7.6)),(500,262),5)]
for o in obj: print(o[0],np.round(o[1],2),o[2])
P=np.array([o[1] for o in obj]); U=np.array([o[2] for o in obj],float); W=np.array([o[3] for o in obj],float)
def Rm(r):
    az,el,ro=r; f=np.array([-np.cos(el)*np.cos(az),np.sin(el),np.cos(el)*np.sin(az)]); rt=np.cross(f,(0,1,0)); rt/=np.linalg.norm(rt); up_=np.cross(rt,f); c,s=np.cos(ro),np.sin(ro); return np.array([c*rt+s*up_,s*rt-c*up_,f])      # lignes : droite, bas, avant
def proj(q,X): R=Rm(q[3:6]); Y=(np.atleast_2d(X)-q[:3])@R.T; return np.stack([q[7]+q[6]*Y[:,0]/Y[:,2],q[8]+q[6]*Y[:,1]/Y[:,2]],1)
def res(q): return np.r_[((proj(q,P)-U)/W[:,None]).ravel(),(q[7]-720)/250,(q[8]-410)/200,(q[6]-2200)/900]
best=None
for az in (-1.2,-.8,-.4,.2,.6,1.0,1.3):
    for d in (50,100,160):
        for el in (.2,0,-.3):
            c=np.array([22,2,-208.]); f=np.array([-np.cos(el)*np.cos(az),np.sin(el),np.cos(el)*np.sin(az)]); q0=np.r_[c-f*d,az,el,0,30*d,720,410]
            try: r=least_squares(res,q0,loss="soft_l1",max_nfev=600,x_scale=np.r_[10,10,10,.1,.1,.1,300,100,100])
            except Exception as x: continue
            if best is None or r.cost<best.cost: best=r
q=best.x; print("cout %.2f"%best.cost,"camera",np.round(q[:3],1),"az %.1f el %.1f roulis %.1f f %.0f centre %.0f %.0f"%(*np.degrees(q[3:6]),q[6],q[7],q[8]))
for o,p in zip(obj,proj(q,P)): print("  %-14s %s mesure %s ecart %s"%(o[0],np.round(p,1),o[2],np.round(p-o[2],1)))
np.save("cam_rangee.npy",q)
def plan(p,a): R=Rm(q[3:6]); d=np.array([(p[0]-q[7])/q[6],(p[1]-q[8])/q[6],1])@R; t=(a-q[2])/d[2]; return (q[:3]+t*d)[:2]
for dA in (0,-.38):
  for nom,pts,a in (("tube axe",[(22,220),(50,320),(85,455),(120,590),(158,740)],-196.75),("S",[(88,385)],-196.75),("K",[(125,250)],-197.2),("I",[(117,455)],-197.4),("potence",[(55,460)],-196.1),("P attendu",[(5,170)],-197.0)):
    a+=dA; print(nom,"a=%.2f"%a," ".join("(%.2f;%.2f)"%tuple(plan(p,a)) for p in pts))
A,B=plan((22,220),-196.75),plan((158,740),-196.75); print("pente du tube : %.1f deg de la verticale (72,5 -> 18,5)"%np.degrees(np.arctan2(A[0]-B[0],A[1]-B[1])))
print("modele : tube", np.round(proj(q,[np.r_[K._tour2(K.R_RAC,K.R_P,-72.5),-196.75],np.r_[K._tour2(K.R_BOUT,K.R_P,-72.5),-196.75]]),0).tolist(),"P",np.round(proj(q,[np.r_[K.R_P,-196.9]]),0).tolist(),"I",np.round(proj(q,[np.r_[K.R_I,-197.4]]),0).tolist())
