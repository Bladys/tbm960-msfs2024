# -*- coding: utf-8 -*-
"""Video 960, image 1820 (porte GAUCHE, arriere, vue de dehors) : camera puis fente. Image retournee gauche-droite pour garder le repere (a, u, v) ; hauteur etiree de 1,4237 corrigee."""
import numpy as np, json
from scipy.optimize import least_squares
from m_porte900e import R_, Rc
AS=1.4237; I=lambda P: (np.atleast_2d(np.array(P,float))/np.array([1,AS]))*np.array([-1,1]); PP=np.array([-586.,469/AS])
def pj(cam,P):
    Q=(np.atleast_2d(np.array(P,float))-cam[:3])@Rc(cam).T; return PP+cam[6]*Q[:,:2]/np.maximum(Q[:,2:],.5)
T27=np.tan(np.radians(12.7)); PLI=-80.70; dz=lambda a: T27*np.maximum(0,PLI-a); uf=lambda a: 5.95+(-a-45.05)*.75/42.25-.03
l,h=3.05,.32; w=(l-2*h)/5; FN=[-82.2175-(h+w*(.5+2*k)) for k in range(3)]          # centres des noeuds fixes = fenetres
WI=I([(519,371.5),(571.5,374.5),(624,378)]); LIB=I([(410,776.5),(460,783.5),(510,789.5),(560,795.5),(610,803.5),(660,809.5),(710,816.5),(745,820.5)]); LIBAV=I([(385,773.5)])
BP=I([(767.5,510),(766.5,560),(765,610),(764.2,650),(763.2,690),(761.7,730),(760.5,780),(759.5,810)]); BB=I([(765.5,350),(765.5,420)])
N=7
def dist(P,L):
    L=L[np.argsort(L[:,0])]; r=[]
    for p in P:
        k=int(np.argmin(np.hypot(*(L-p).T))); k=min(max(k,1),len(L)-2); e=L[k+1]-L[k-1]; q=p-L[k-1]; r.append((e[0]*q[1]-e[1]*q[0])/max(np.linalg.norm(e),1e-6))
    return np.array(r)
def res(x,det=False,fp=1038.,sf=.35):
    c=x[:N]; uw,vw,da=x[N:N+3]; g={}
    g["fenetres"]=(pj(c,[(a+da,uw,vw) for a in FN])-WI).ravel()
    A=np.linspace(-87.3,-80.7,30); g["libre"]=dist(LIB,pj(c,np.c_[A,uf(A),-dz(A)]))
    U=np.linspace(1.3,6.8,30); P=pj(c,np.c_[U*0-87.28,U,U*0-dz(-87.28)]); g["bord_panneau"]=np.interp(BP[:,1],P[:,1],P[:,0])-BP[:,0]
    U=np.linspace(-.3,1.5,20); P=pj(c,np.c_[U*0-87.28,U,U*0]); g["bord_bande"]=np.interp(BB[:,1],P[:,1],P[:,0])-BB[:,0]
    g["reg"]=np.array([(uw-.10)/.10,vw/.03,da/.15,np.log(c[6]/fp)/sf]); return g if det else np.concatenate(list(g.values()))
def cale(fp=1038.,sf=.35):
    S=[]
    for a0 in (-76,-82,-88):
        for u0 in (3,7,12):
            for d in (-12,-20,-32):
                t=np.array([-84.,3.3,0])-np.array([a0,u0,d]); yaw=np.arctan2(t[2],t[0]); pit=np.arcsin(t[1]/np.linalg.norm(t)); x0=np.r_[a0,u0,d,yaw,pit,0,50*np.linalg.norm(t),.1,0,0]
                try: q=least_squares(res,x0,x_scale=[3,2,5,.2,.2,.1,300,.05,.02,.1],loss="soft_l1",max_nfev=400,kwargs=dict(fp=fp,sf=sf)); S.append((q.cost,q.x))
                except Exception: pass
    S.sort(key=lambda t:t[0]); return S
def inv(c,p,v,plie=0,a0=-84.,u0=1.3):
    p=I([p])[0]; s=least_squares(lambda z: pj(c,[(z[0],z[1],v-(dz(z[0]) if plie else 0))])[0]-p,(a0,u0)); return s.x
if __name__=="__main__":
    for fp in (1038.,750.,1400.):
        S=cale(fp,.1); c,x=S[0]; C=x[:N]; t=np.array([-84,1.5,0])-C[:3]; print("\nf vise %.0f cout %.1f"%(fp,c),"camera a %.1f u %.1f v %.1f lacet %.1f tangage %.1f roulis %.1f f %.0f"%(*x[:3],*np.degrees(x[3:6]),x[6]),"fenetres u %.2f v %.2f decalage %.2f"%tuple(x[N:]),"| vers la fente : de biais %.0f deg, de dessous %.0f deg"%(np.degrees(np.arctan2(C[0]+84,-C[2])),np.degrees(np.arctan2(C[1]-1.4,-C[2]))))
        for k,v in res(x,True).items(): print("   %-12s"%k,np.round(v,1))
        f=lambda P,v,pl: " ".join("a%.2f u%.2f |"%tuple(inv(C,p,v,pl)) for p in P)
        H=[(420,425),(500,427),(560,430),(620,435),(690,439),(745,440)]; B=[(420,443),(500,447),(560,448),(620,450),(690,455),(745,458)]
        print("  haut du trait, v 0 bande  :",f(H,0,0)); print("  bas du trait, v 0 plie    :",f(B,0,1)); print("  bas du trait, v 0 bande   :",f(B,0,0)); print("  bout avant de la fente    :",f([(395,432),(402,428)],0,0)); print("  coin du panneau plie v 0  :",f([(768.5,453)],0,1)," ligne de peau du ventre (sombre, y 355) v 0 :",f([(520,352),(600,357)],0,0))
    json.dump(list(map(float,x)),open("cam1820.json","w"))
