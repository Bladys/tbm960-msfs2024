# -*- coding: utf-8 -*-
"""Video 960, image 1872 (porte DROITE, arriere, vue de l'interieur) : camera, puis voile, arete et rampe arriere. Hauteur de l'image etiree de 1,4237 -> corrigee. Repere porte (a, u, v)."""
import numpy as np, json
from scipy.optimize import least_squares
from m_porte900e import R_, Rc
AS=1.4237; I=lambda P: np.atleast_2d(np.array(P,float))/np.array([1,AS]); PP=np.array([789.6,626/AS])
def pj(cam,P): 
    Q=(np.atleast_2d(np.array(P,float))-cam[:3])@Rc(cam).T; return PP+cam[6]*Q[:,:2]/np.maximum(Q[:,2:],.5)
VL=I([(42.3,827),(136.8,811),(233.4,789),(333.4,767.2)]); BL=I([(385.8,796.1),(461,781.9),(539.5,768.4)])
LB=I([(60,859.7),(150,844),(240,824),(339,802)])                     # bord bas de la latte
HB=I([(60,781.9),(150,765),(250,744.5),(346,725.7)])                 # bord haut visible de la latte
T27=np.tan(np.radians(12.7)); PLI=-80.70; dz=lambda a: T27*np.maximum(0,PLI-a)
NM="as_ ps ab pb us ub uc ul uh vh".split(); N=7
def res(x,det=False,fp=(1800,500)):
    c=x[:N]; y=dict(zip(NM,x[N:])); g={}
    g["latte"]=(pj(c,[(y["as_"]+y["ps"]*(3-i),y["us"],.26) for i in range(4)])-VL).ravel()
    g["lame"]=(pj(c,[(y["ab"]-y["pb"]*i,y["ub"],.20) for i in range(3)])-BL).ravel()
    B=pj(c,[(-87.28,.13,0),(-87.28,y["uc"],0)]); g["bande"]=np.array([B[0,0]-728.4,B[0,1]-675.6/AS,B[1,0]-728.4,B[1,1]-797/AS])
    P=pj(c,[(-87.28,2.6,-dz(-87.28)),(-87.28,3.3,-dz(-87.28))]); k=lambda yy:np.interp(yy,P[:,1],P[:,0]) if P[1,1]>P[0,1] else 0; q=(P[1]-P[0])/(P[1,1]-P[0,1]); g["panneau"]=np.array([P[0,0]+q[0]*(yy/AS-P[0,1])-xx for xx,yy in ((760.5,890),(760.5,933))])
    a=np.linspace(-82,-74,20); L=pj(c,np.c_[a,a*0+y["ul"],a*0+.16]); H=pj(c,np.c_[a,a*0+y["uh"],a*0+y["vh"]]); o=lambda L,P: P[:,1]-np.interp(P[:,0],L[np.argsort(L[:,0]),0],L[np.argsort(L[:,0]),1]); g["bas_latte"]=o(L,LB)*.7; g["haut_latte"]=o(H,HB)*.5
    pr=dict(as_=(-81.9,.4),ps=(1.5,.15),ab=(-82.6,.35),pb=(1.14,.10),us=(.50,.04),ub=(.68,.06),uc=(1.35,.3),ul=(.93,.04),uh=(.28,.04),vh=(.32,.04)); g["reg"]=np.array([(y[k]-m)/s for k,(m,s) in pr.items()]+[np.log(c[6]/fp[0])/np.log(1+fp[1]/fp[0])])
    return g if det else np.concatenate(list(g.values()))
def cale(fp):
    S=[]
    for a0 in (-76,-80,-84):
        for u0 in (1.5,4,8):
            for d in (18,30,45):
                t=np.array([-84.,.9,0])-np.array([a0,u0,d]); yaw=np.arctan2(t[2],t[0]); pit=np.arcsin(t[1]/np.linalg.norm(t)); x0=np.r_[a0,u0,d,yaw,pit,0,65*np.linalg.norm(t), -81.9,1.5,-82.6,1.14,.5,.68,1.35,.93,.28,.32]
                try: q=least_squares(res,x0,x_scale=np.r_[3,2,5,.2,.2,.1,300,.3,.1,.3,.1,.05,.05,.2,.05,.05,.05],loss="soft_l1",max_nfev=400,kwargs=dict(fp=fp)); S.append((q.cost,q.x))
                except Exception as e: pass
    S.sort(key=lambda t:t[0]); return S
def inv(c,p,v,a0=-84.,plie=0,u0=1.5):
    p=I([p])[0]; f=lambda z: pj(c,[(z[0],z[1],v-(dz(z[0]) if plie else 0))])[0]-p; s=least_squares(f,(a0,u0)); return s.x
if __name__=="__main__":
    for fp in ((1800,500),(1200,200),(2600,400)):
        S=cale(fp); c,x=S[0]; print("\nf vise",fp,"cout %.1f"%c,"camera a %.1f u %.1f v %.1f lacet %.1f tangage %.1f roulis %.1f f %.0f"%(*x[:3],*np.degrees(x[3:6]),x[6]),"| angle de vue sur la porte : de biais %.0f, de dessous %.0f deg"%(np.degrees(np.arctan2(x[0]+84,x[2])),np.degrees(np.arctan2(x[1]-1,x[2])))); print("  "," ".join("%s=%.2f"%k for k in zip(NM,x[N:])))
        for k,v in res(x,True).items(): print("   %-10s"%k,np.round(v,1))
        C=x[:N]; f=lambda P,v,pl=0: " ".join("a%.2f u%.2f |"%tuple(inv(C,p,v,plie=pl)) for p in P)
        print("  haut du voile (v .14)   :",f([(375.8,838),(460,824.5),(560,808),(728,796)],.14)); print("  arete (v .72 plie)      :",f([(128.4,929.3),(217.9,895.6),(270.5,882.9),(375.8,878.4),(481,873.2),(586.3,867.2),(686.3,862)],.72,1))
        print("  arete, v .62            :",f([(128.4,929.3),(217.9,895.6),(270.5,882.9),(375.8,878.4),(481,873.2),(586.3,867.2),(686.3,862)],.62,1))
        print("  crete rampe ar (v .72)  :",f([(690,880),(690,933)],.72,1)); print("  pied rampe ar (v .14)   :",f([(716,880),(722,900),(726,933)],.14,1)); print("  silhouette, v 0 plie    :",f([(757.4,833.5),(761.6,862),(760.5,900)],0,1)); json.dump(list(map(float,x)),open("cam1872_%d.json"%fp[0],"w"))
