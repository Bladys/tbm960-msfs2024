# -*- coding: utf-8 -*-
"""rampe rangee : deux images video (11:40 et 12:50) calees sur l'escalier releve du modele, puis triangulation du tube"""
import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import numpy as np, mouv_fus_escalier as K
from scipy.optimize import least_squares
D=np.array([.857,.515]); O=np.array([11.87,-15.12])+.10*D+.06*np.array([.515,-.857]); up=np.array([-.515,.857]); up=up if up[1]>0 else -up
def loc(p,g="ESCALIER"): return (K.FERME[g]@np.r_[p,1])[:3]
ctr=lambda w,h,z=0: loc(np.r_[O+h*up+z*D,-w])
N={"trou av":ctr(-4.19,2.13),"trou mi":ctr(0,2.13),"trou ar":ctr(4.05,2.13),"coin bas av":ctr(-7.3,0),"coin haut av":ctr(-7.3,4.02),"coin haut ar":ctr(7.3,4.02),"coin bas ar":ctr(7.3,0),"galet":loc((14.25,-17.0,-8.1)),
   "nez bas av":loc((22.78,-19.2,6.4),"ESC_MARCHE_BAS"),"nez bas ar":loc((22.78,-19.2,-6.4),"ESC_MARCHE_BAS"),"nez mi av":loc((13.30,-9.3,6.4),"ESC_MARCHE_MI"),"nez mi ar":loc((13.30,-9.3,-6.4),"ESC_MARCHE_MI"),"E av":loc((16.0,-14.71,7.6)),"E ar":loc((15.45,-15.4,-7.6))}
A={"trou av":(222,406,1),"trou mi":(297,411,1),"trou ar":(383,423,1),"coin bas av":(153,336,3),"coin haut av":(168,470,4),"coin haut ar":(478,522,3),"coin bas ar":(476,352,4),"galet":(433,245,3),"nez bas av":(222,533,3),"nez bas ar":(452,590,3),"nez mi av":(240,745,4),"nez mi ar":(445,812,4),"E av":(160,245,6),"E ar":(500,262,5)}
B={"trou av":(612,968,1.5),"trou mi":(800,1003,1.5),"trou ar":(980,1042,1.5),"coin bas av":(447,878,4),"coin haut av":(425,1037,5),"coin haut ar":(1092,1160,5),"coin bas ar":(1150,1003,5),"galet":(1085,872,10),"nez bas av":(485,1117,4),"nez bas ar":(990,1207,4),"nez mi av":(487,1337,4),"nez mi ar":(885,1397,5)}
def Rm(r):
    az,el,ro=r; f=np.array([-np.cos(el)*np.cos(az),np.sin(el),np.cos(el)*np.sin(az)]); rt=np.cross(f,(0,1,0)); rt/=np.linalg.norm(rt); up_=np.cross(rt,f); c,s=np.cos(ro),np.sin(ro); return np.array([c*rt+s*up_,s*rt-c*up_,f])
def proj(q,X): R=Rm(q[3:6]); Y=(np.atleast_2d(X)-q[:3])@R.T; return np.stack([q[7]+q[6]*Y[:,0]/Y[:,2],q[8]+q[6]*Y[:,1]/Y[:,2]],1)
def cale(T,c0,elev,f0,sc=(250,200,900),sauf=()):
    n=[k for k in T if k not in sauf]; P=np.array([N[k] for k in n]); U=np.array([T[k][:2] for k in n],float); W=np.array([T[k][2] for k in n],float)
    res=lambda q: np.r_[((proj(q,P)-U)/W[:,None]).ravel(),(q[7]-c0[0])/sc[0],(q[8]-c0[1])/sc[1],(q[6]-f0)/sc[2]]; best=None
    for az in (-1.2,-.8,-.4,0,.3,.6,1.0,1.3):
        for d in (30,60,120):
            for el in elev:
                c=np.array([22,2,-208.]); f=np.array([-np.cos(el)*np.cos(az),np.sin(el),np.cos(el)*np.sin(az)])
                try: r=least_squares(res,np.r_[c-f*d,az,el,0,30*d,c0],loss="soft_l1",max_nfev=600,x_scale=np.r_[10,10,10,.1,.1,.1,300,100,100])
                except Exception: continue
                if best is None or r.cost<best.cost: best=r
    q=best.x; e=proj(q,P)-U; print("cout %.2f"%best.cost,"camera",np.round(q[:3],1),"az %.1f el %.1f roulis %.1f f %.0f centre %.0f %.0f"%(*np.degrees(q[3:6]),q[6],q[7],q[8])); print("    "," ; ".join("%s %s"%(k,np.round(x,1).tolist()) for k,x in zip(n,e))); return q
def ray(q,p): R=Rm(q[3:6]); d=np.array([(p[0]-q[7])/q[6],(p[1]-q[8])/q[6],1])@R; return q[:3],d/np.linalg.norm(d)
def tri(a,b):
    (o1,d1),(o2,d2)=a,b; n=np.cross(d1,d2); M=np.stack([d1,-d2,n],1); t=np.linalg.solve(M,o2-o1); return (o1+t[0]*d1+o2+t[1]*d2)/2,t[2]*np.linalg.norm(n)
if __name__=="__main__":
    qa=cale(A,(720,410),(.2,0,-.3),2200); qb=cale(B,(720,1230),(-.3,-.7,-1.0),2200); np.save("cam_rangee_a.npy",qa); np.save("cam_rangee_b.npy",qb)
    X,e=tri(ray(qa,(158,745)),ray(qb,(313,1336))); print("bout du tube (pointe)",np.round(X,2),"ecart des rayons %.2f"%e)
    # droite du tube : intersection des deux plans
    ta=[(22,220),(158,745)]; tb=[(205,970),(313,1336)]
    na=np.cross(ray(qa,ta[0])[1],ray(qa,ta[1])[1]); nb=np.cross(ray(qb,tb[0])[1],ray(qb,tb[1])[1]); na/=np.linalg.norm(na); nb/=np.linalg.norm(nb); u=np.cross(na,nb); u/=np.linalg.norm(u); u*=np.sign(u[1]); P0=np.linalg.lstsq(np.array([na,nb,u]),np.array([na@qa[:3],nb@qb[:3],u@X]),rcond=None)[0]
    print("tube : direction",np.round(u,3),"angle des plans %.1f"%np.degrees(np.arccos(abs(na@nb))),"inclinaison dans x-y %.1f deg, vers le nez %.1f deg"%(np.degrees(np.arctan2(u[0],u[1])),np.degrees(np.arctan2(u[2],u[1]))))
    for y in (6,0,-1.1,-6,-10,-12): p=P0+u*(y-P0[1])/u[1]; print("   y %5.1f : x %.2f a %.2f"%(y,p[0],p[2]))
