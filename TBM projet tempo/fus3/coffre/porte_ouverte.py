# porte du coffre ouverte (axe neuf et axe de la base) posee sur LVYd et LVY1
import sys, os, numpy as np
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
sys.path[:0]=[W+"fus3/coffre", W+"fus3/coffre/src"]
from lvyd import Cam, planche
import cotes_fuselage as F
from coupe import charge
def rot(A,B,deg):
    A,B=np.array(A),np.array(B); u=(B-A)/np.linalg.norm(B-A); t=np.radians(deg); K=np.array([[0,-u[2],u[1]],[u[2],0,-u[0]],[-u[1],u[0],0]]); R=np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K; M=np.eye(4); M[:3,:3]=R; M[:3,3]=A-R@A; return M
Mn=F.etat(soute=1.0)["PORTE_SOUTE"]; Mv=rot((24.763,8.283,-79.0),(25.326,7.805,-90.6),-112.0); print("ecart nouvelle matrice / rotation", np.abs(Mn-rot(*F.AXES["PORTE_SOUTE"])).max())
z=np.load("fus_n.npz"); S={}
for nom,M in (("NEUF",Mn),("BASE",Mv)):
    v=z["SOUTE_PORTE_PEAU|v"]; S["PORTE_%s|v"%nom]=v@M[:3,:3].T+M[:3,3]; S["PORTE_%s|t"%nom]=z["SOUTE_PORTE_PEAU|t"]
np.savez("porte_ouverte.npz",**S)
v=z["SOUTE_PORTE_PEAU|v"]; i=int(np.argmin(v[:,1])); print("bas de porte ferme",v[i].round(2),"ouvert neuf",(S["PORTE_NEUF|v"][i]).round(2),"base",(S["PORTE_BASE|v"][i]).round(2))
for cam,ph in (("LVYd_j","LVYd.jpg"),("LVY1_j","LVY1.jpg")):
    c=Cam(cam); p=np.concatenate([c.proj(S["PORTE_NEUF|v"]),c.proj(S["PORTE_BASE|v"])]); lo=np.maximum(p.min(0)-15,0); hi=np.minimum(p.max(0)+15,[c.w,c.h]); print(cam,lo.round(),hi.round())
    if (hi-lo).min()>40: planche(c,ph,"porte_ouverte.npz",["PORTE_NEUF","PORTE_BASE"],tuple(int(q) for q in (*lo,*hi)),W+"fus3/coffre/essais/porte_%s.jpg"%cam,taille=1100,gamma=1.6)
