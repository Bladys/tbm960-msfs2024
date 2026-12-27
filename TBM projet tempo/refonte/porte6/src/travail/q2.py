import sys,numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; D=T+"refonte/porte6/src/travail/"; sys.path[:0]=[T+"refonte/avion/src/fuselage"]
import surface_fuselage as SF, tolerie as TO, cotes_fuselage as F
def sa(P): th=np.arctan2(P[:,0],P[:,1]-SF.YC(P[:,2])); return np.stack([TO._long(th,P[:,2])-TO._long(np.zeros(len(P)),P[:,2]),P[:,2]],1)
z=np.load(D+"nuage.npz"); sad,m,nom=z["sad"],z["M"],z["noms"]; t=np.load(T+"refonte/porte6/src/peau_table.npz"); DD=t["D"]; from scipy.interpolate import RectBivariateSpline as RB
S_=t["s0"]+t["h"]*np.arange(DD.shape[0]); A_=t["a0"]+t["h"]*np.arange(DD.shape[1]); f=RB(S_,A_,DD)
g=np.array(["COCKPIT_COQUE|CKP_COQUE__CUIR" in x for x in nom])[m]&(sad[:,1]>-125)&(sad[:,1]<-100); p=sad[g]; e=-p[:,2]-f.ev(p[:,0],p[:,1])
for c in (1,-1): print(c,[(S,round(float(np.sort(p[k,1])[:5].mean()),2)) for S in np.arange(14,64,1.) for k in [(np.abs(p[:,0]*c-S)<.3)&(np.abs(e)<.1)] if k.sum()>4])
# trajectoire du bord de porte : e(d) pour un point du contour, au depart de (e0, -Dp)
k,C=F.contour("pilote"); C=TO.direct(sa(k.point(C))); L=TO.longueur(C); A,B,w=F.AXES["PORTE_PILOTE"]
def bord(q,e,d):
    th=TO.tour(TO._angle(q[:,0]+TO._long(np.zeros(len(q)),q[:,1]),q[:,1])); return SF.point(th,q[:,1],d)
W=TO._dehors(C); n=len(C)
def sd(Q):
    B_=np.roll(C,-1,0); u=B_-C; r=Q[:,None]-C[None]; tt=np.clip((r*u).sum(2)/(u*u).sum(1),0,1); dd=np.linalg.norm(r-tt[...,None]*u,axis=2); i=dd.argmin(1); cr=u[i,0]*r[np.arange(len(Q)),i,1]-u[i,1]*r[np.arange(len(Q)),i,0]; return np.where(cr>0,-1,1)*dd.min(1)
def depth(P):
    q=sa(P); 
    d=np.zeros(len(P))
    for _ in range(10):
        X0=bord(q,0,0.); th=TO.tour(TO._angle(q[:,0]+TO._long(np.zeros(len(q)),q[:,1]),q[:,1])); N=SF.normale(th,q[:,1]); d=((P-X0)*N).sum(1); q=sa(P-d[:,None]*N)
    return q,d
idx=np.arange(0,n,4); q0=C[idx]
print("s a | drift de/profondeur pour un point interieur a e=0, D=2.6 : e quand d = -2,-1.5,-1,-.5,0,+.3")
P0=bord(q0,0,-f.ev(q0[:,0],q0[:,1])); R=[]
for ang in np.r_[0,.5,1,1.5,2,3,4,5,6,7,8,9,10,12,14,16,20,25,30,40]:
    P=F.rot(P0,A,B,-ang); q,d=depth(P); R.append(np.c_[sd(q),d])
R=np.array(R)
for i,j in enumerate(idx):
    d=R[:,i,1]; e=R[:,i,0]; o=np.argsort(d); print(q0[i].round(1),"D %.2f"%-d[0]," ".join("%5.2f"%np.interp(v,d[o],e[o]) for v in (-2,-1.5,-1,-.5,0,.3)), "dmax %.1f"%d.max())
