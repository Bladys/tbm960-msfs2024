# -*- coding: utf-8 -*-
"""Photo z1ljcq (TBM 900, porte droite vue du puits) : camera et section de porte cherchees ensemble, avec le pli arriere, l'horizon et l'angle d'ouverture. Repere porte (a, u, v) en pouces."""
import numpy as np, itertools, sys, json
from scipy.optimize import least_squares
PP=np.array([640.,360.])
def R_(d,roll):
    d=d/np.linalg.norm(d); up=np.array([0,-1.0,0]); r=np.cross(d,up); r/=np.linalg.norm(r); dn=np.cross(d,r); c,s=np.cos(roll),np.sin(roll); return np.array([c*r+s*dn,-s*r+c*dn,d])
def Rc(cam): return R_(np.array([np.cos(cam[3])*np.cos(cam[4]),np.sin(cam[4]),np.sin(cam[3])*np.cos(cam[4])]),cam[5])
def proj(cam,P):
    Q=(np.atleast_2d(P)-cam[:3])@Rc(cam).T; z=np.maximum(Q[:,2:],.3); q=Q[:,:2]/z; r2=(q**2).sum(1,keepdims=True); return cam[8:10]+cam[6]*q*(1+cam[7]*r2)
RA=[(919.7,282),(872.8,311),(833.5,335.5),(799.5,355.5),(771,374),(746.7,389)]; MI=[(736.3,401.3),(718,411.7),(703,420.7),(688.7,429.3),(676.3,437.3),(664.8,443.7)]; AV=[(637,459.7),(629.2,464.3),(622,468.7),(613.7,472.7),(607.3,476),(601.7,479.3),(596,482.7),(590.7,485.7)]
BR=[(1049,224),(1000,252),(955,276.5)]; BM=[(659,450.3),(651,455)]
BORD=[(1265,459.5),(1170,474),(1095,488),(1000,501),(915,516),(850,525.3),(800,531.2),(750,536.7),(700,542.5),(666.7,546.7),(580,554)]
ARETE=[(823.3,485),(783.3,494.2),(750,502.5),(700,514.2),(650,525),(600,535)]; PIED=[(850,505),(800,517.5),(750,525.8),(700,532.5),(658,538.3)]
HAUT=[(800,405),(746.7,431.7),(716.7,445.8),(691.7,457.5)]; PLIS=[(818,403),(824,430),(835,480)]; HOR=[(487,567),(571,551)]; DESSOUS=[(748,398),(800,367.5),(850,338),(900,310)]          # bord bas de la latte arriere
uf=lambda a: 5.95+(-a-45.05)*.75/42.25-.03
PLI=-80.70
N=10; NOMS="ul vl r0 pr m0 pm h0 ph b0 av0 pav axe tf th dl vp xe xf vf uh".split()
def dist(P,L):
    r=[]
    for p in np.array(P,float):
        k=int(np.argmin(np.hypot(*(L-p).T))); k=min(max(k,1),len(L)-2); e=L[k+1]-L[k-1]; w=p-L[k-1]; r.append((e[0]*w[1]-e[1]*w[0])/max(np.linalg.norm(e),1e-6))
    return np.array(r)
def res(x,detail=False):
    cam=x[:N]; y=dict(zip(NOMS,x[N:])); g={}; pj=lambda P: proj(cam,np.array(P,float)); pl=lambda a,v: v-y["tf"]*np.maximum(0,PLI-a)
    g["coin"]=(pj([(-87.2,.03,.14)])-[(1165,133)]).ravel(); g["axe"]=(pj([(y["axe"],0,0)])-[(1067,200)]).ravel()
    g["lame_ar"]=(pj([(y["h0"]+y["ph"]*i,.66,.24) for i in range(3)])-BR).ravel(); g["latte_ar"]=(pj([(y["r0"]+y["pr"]*i,y["ul"],y["vl"]) for i in range(6)])-RA).ravel(); g["latte_mi"]=(pj([(y["m0"]+y["pm"]*i,y["ul"],y["vl"]) for i in range(6)])-MI).ravel()
    g["lame_mi"]=(pj([(y["b0"]+y["ph"]*i,.66,.24) for i in range(2)])-BM).ravel(); g["latte_av"]=(pj([(y["av0"]+y["pav"]*i,y["ul"],y["vl"]) for i in range(8)])-AV).ravel()
    A=np.linspace(-87.2,-47,90); g["bord"]=dist(BORD,pj(np.c_[A,uf(A),pl(A,.12)])); B=np.linspace(-80.7,-47,60)
    g["arete"]=dist(ARETE,pj(np.c_[B,uf(B)-y["xe"],B*0+y["vp"]])); g["pied"]=dist(PIED,pj(np.c_[B,uf(B)-y["xf"],B*0+y["vf"]])); g["haut"]=dist(HAUT,pj(np.c_[B,B*0+y["uh"],B*0+y["vp"]])); U=np.linspace(1.4,5.6,40); g["pli"]=dist(PLIS,pj(np.c_[U*0+PLI,U,U*0+y["vp"]])); g["bas_latte"]=dist(DESSOUS,pj(np.c_[B*1.12+10,B*0+.90,B*0+.19]))*.5
    bas=np.array([y["dl"],np.sin(y["th"]),-np.cos(y["th"])]); g["horizon"]=np.array([(Rc(cam).T@np.r_[(np.array(p)-cam[8:10])/cam[6],1.0])@bas/np.linalg.norm(np.r_[(np.array(p)-cam[8:10])/cam[6],1.0])*cam[6]/4 for p in HOR])
    pr=dict(ul=(.50,.05),vl=(.25,.05),pr=(1.2,.35),pm=(1.1,.35),ph=(1.12,.12),pav=(1.06,.03),tf=(.2254,.03),th=(np.radians(82),.05),dl=(0,.03),vf=(.25,.12),axe=(-85.6,.6)); g["reg"]=np.array([(y[k]-m)/s for k,(m,s) in pr.items()]+[cam[7]/.05])
    return g if detail else np.concatenate(list(g.values()))
LO=np.array([-125,1,3,-1.8,-1.5,-3.2,250,-.4,-200,-300, .2,.1,-86,.6,-82,.6,-88,.6,-74,-72,.8,-88,.05,1.0,-.1,.2,.2,-.2,.05,.9]); HI=np.array([-60,12,30,1.8,1.5,3.2,3000,.4,1500,1100, .8,.6,-74,2.6,-64,2.4,-80,2.0,-56,-50,1.4,-82,.45,1.7,.1,1.6,2.6,1.6,.9,3.2])
XS=np.array([5,2,2,.2,.2,.2,300,.1,100,100,.1,.1,1,.1,1,.1,1,.1,1,1,.1,1,.05,.1,.03,.2,.3,.3,.2,.3])
def cale(fixe=None,n=99):
    S=[]
    for a0,u0,v0,f0,ro in itertools.product((-88,-98),(5.0,7.0),(8,14),(450,800),(-.2,)):
        t=np.array([-70,3.5,.3])-np.array([a0,u0,v0]); yaw=np.arctan2(t[2],t[0]); pit=np.arcsin(t[1]/np.linalg.norm(t))
        x0=np.r_[a0,u0,v0,yaw,pit,ro,f0,0, .5,.25,-81,1.2,-73.5,1.1,-85,1.12,-67.5,-64,1.06,-85.6,.225,1.43,0,.8,1.0,.45,.25,1.7]
        try: q=least_squares(res,np.clip(x0,LO+1e-6,HI-1e-6),bounds=(LO,HI),x_scale=XS,loss="soft_l1",max_nfev=250); S.append((q.cost,q.x))
        except Exception as e: print("echec",e)
    S.sort(key=lambda t:t[0]); return S
if __name__=="__main__":
    S=cale(); print("couts",np.round([s[0] for s in S],1))
    for c,x in S[:1]+[s for s in S[1:] if s[0]<S[0][0]*1.5 and np.abs(s[1][:7]-S[0][1][:7]).max()>1][:2]:
        print("\ncout %.1f camera a %.1f u %.1f v %.1f lacet %.2f tangage %.2f roulis %.2f f %.0f k1 %.3f"%(c,*x[:8])); print("  "," ".join("%s=%.3f"%k for k in zip(NOMS,x[N:])), " ouverture %.1f deg, pli %.1f deg"%(np.degrees(x[N+13]),np.degrees(np.arctan(x[N+12]))))
        for k,v in res(x,True).items(): print("  %-9s"%k,np.round(v,1))
    json.dump([list(map(float,s[1])) for s in S[:3]],open("cam900c.json","w"))
