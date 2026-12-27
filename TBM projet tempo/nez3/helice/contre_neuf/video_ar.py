# -*- coding: utf-8 -*-
"""camera de l'image video f1096.38 (face arriere, pale basse) calee sur contour de pale + vis + bord du cone ; puis marquages ramenes sur l'intrados"""
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/helice/src")
import numpy as np, cotes as K
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
CX,CY=(1920-1500)*1172/2340,1080*1172/2340
BA=np.array([(181.3,280),(182.5,300),(183.8,320),(186.3,340),(188.8,360),(190.8,380),(195.8,400),(200,420),(204,440),(208.3,460),(213.3,480),(219.8,500),(226,520),(232.5,540),(240,560),(246,580),(252.3,600),(260,620),(266.7,640),(273.7,660),(281,680),(289.3,700),(299,720),(311,740),(320,760),(329.3,780),(339,800),(349.7,820),(360.7,840),(370.7,860),(381.7,880),(394,900),(405.7,920),(415,936)],float)
BF=np.array([(379.5,260),(400,280),(413.8,300),(427.5,320),(439.5,340),(450,360),(459.3,380),(470,400),(480,420),(489.5,440),(500,460),(509.3,480),(519.5,500),(530,520),(540,540),(567.3,598),(599.7,667),(621,712),(661,790),(701,880),(728,936)],float)
VIS=np.array([(404.3,157.1),(441.7,71.4)]); BORD=np.array([(469.3,40),(459.3,60),(450,100),(430.7,140),(419.3,160)],float)
JAUNE=np.array([(570,931.7),(615,908.3)])
RR=np.linspace(10.2,36,60)
def sec(r,n=30,dv=0.,kt=1.):
    ex,inn=K.section(r,n); return ex,inn
SEC=[sec(r) for r in RR]
def monde(P2,r,b,th=270.):
    """P2 (x vers BA, y vers extrados), r -> repere helice"""
    P2=np.atleast_2d(P2); t,bb=np.radians(th),np.radians(b); c,s=np.cos(t),np.sin(t); tg=P2[:,0]*np.cos(bb)-P2[:,1]*np.sin(bb); ax=P2[:,0]*np.sin(bb)+P2[:,1]*np.cos(bb); r=np.broadcast_to(r,tg.shape)
    return np.stack([r*c-tg*s,r*s+tg*c,ax],1)
def proj(p,X):
    f=np.exp(p[0]); R=Rot.from_rotvec(p[1:4]).as_matrix(); q=(X-p[4:7])@R.T; return np.stack([CX+f*q[:,0]/q[:,2],CY+f*q[:,1]/q[:,2]],1)
def init(pos,cible,f,up=(0,1,0)):
    z=np.array(cible,float)-pos; z/=np.linalg.norm(z); x=np.cross(z,up); x/=np.linalg.norm(x); y=np.cross(z,x); return np.r_[np.log(f),Rot.from_matrix(np.array([x,y,z])).as_rotvec(),pos]
def lignes(p,b,off=(0,0)):
    A,B=[],[]; q0=proj(p,monde([[0,0]],10,b))[0]; q1=proj(p,monde([[0,0]],36,b))[0]; u=(q1-q0)/np.linalg.norm(q1-q0); n=np.array([u[1],-u[0]])
    for r,(ex,inn) in zip(RR,SEC):
        q=proj(p,monde(np.vstack([ex,inn]),r,b)); h=q@n; A.append(q[h.argmin()]); B.append(q[h.argmax()])
    A,B=np.array(A),np.array(B); return (A,B) if A[:,0].mean()<B[:,0].mean() else (B,A)
def dist(P,L):
    a=L[:-1]; ab=L[1:]-a; l2=(ab**2).sum(1)+1e-9; t=np.clip(((P[:,None]-a)*ab).sum(2)/l2,0,1); d=P[:,None]-(a+t[...,None]*ab); d2=(d**2).sum(2); i=d2.argmin(1); k=np.arange(len(P)); n=np.stack([-ab[i][:,1],ab[i][:,0]],1)/np.sqrt(l2[i])[:,None]; return (d[k,i]*n).sum(1)
AV,RV,AB,RB=-3.75,9.86,-4.32,9.93
def cone(a,r,th): t=np.radians(np.atleast_1d(th)); return np.stack([r*np.cos(t),r*np.sin(t),np.full(len(t),a)],1)
def res(v,w=1.):
    p,b=v[:7],v[7]; A,B=lignes(p,b); vv=proj(p,cone(AV,RV,[270+15.83,270+29.9]))-VIS; c=dist(BORD,proj(p,cone(AB,RB,np.linspace(280,330,60))))
    return np.r_[dist(BA,A),dist(BF,B),vv.ravel()*w,c*.5,(v[0]-np.log(1390))/.25,(b-86.1)/1.5]
if __name__=="__main__":
    best=None
    for f in (1000,1400,2000):
        for d in (35,50,70):
            for a in (0,20,-15):
                for y in (-6,5):
                    pos=np.array([d,y,a*d/50]); 
                    try: g=least_squares(res,np.r_[init(pos,(0,-15,-4),f),86.],loss='soft_l1',f_scale=2,max_nfev=80)
                    except Exception as e: continue
                    if best is None or g.cost<best.cost: best=g; print(f,d,a,y,round(g.cost,1),flush=True)
    g=least_squares(res,best.x,max_nfev=300); v=g.x; np.save("cam_ar.npy",v); r=g.fun
    print("f %.0f pos"%np.exp(v[0]),np.round(v[4:7],1),"calage %.1f"%v[7]); print("BA",np.round(r[:len(BA)],1)); print("BF",np.round(r[len(BA):len(BA)+len(BF)],1)); print("vis, bord",np.round(r[len(BA)+len(BF):],1))
