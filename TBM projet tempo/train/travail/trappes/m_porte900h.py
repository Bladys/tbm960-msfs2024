# -*- coding: utf-8 -*-
"""z1ljcq (TBM 900) recale une derniere fois : la cassure du plateau n'est PLUS supposee au pli. Echelle le long de la porte donnee par les charnieres (centres et longueur des lames), pas des vis libres, abscisse de la cassure libre."""
from m_porte900e import *
import time
CAR,CMI,LL=-83.745,-64.695,3.05
NOMS2="ul vl r0 pr m0 pm av0 pav ph axe tf th dl vp xe xf vf uh ac ulam".split(); XS2=np.r_[XS[:N],.1,.1,1,.1,1,.1,1,.1,.1,.5,.05,.1,.03,.2,.3,.3,.2,.3,1,.1]
LO2=np.r_[LO[:N],.2,.1,-84,.8,-78,.6,-66,.7,.8,-88,.05,1.0,-.1,.2,.2,-.2,.05,.9,-82,.4]; HI2=np.r_[HI[:N],.8,.6,-78,2.4,-68,2.2,-54,1.8,1.4,-84.5,.45,1.7,.1,1.6,2.6,1.6,.9,3.2,-72,.9]; LO2[6]=120; LO2[2]=2
LEAF=[(935,281),(1074,212)]
def res2(x,detail=False,pr=True):
    cam=x[:N]; y=dict(zip(NOMS2,x[N:])); g={}; pj=lambda P: proj(cam,np.array(P,float)); pl=lambda a,v: v-y["tf"]*np.maximum(0,PLI-a)
    g["coin"]=(pj([(-87.2,.03,.14)])-[(1165,133)]).ravel(); g["axe"]=(pj([(y["axe"],0,0)])-[(1067,200)]).ravel()*np.array([1,.05])
    g["lame_ar"]=(pj([(CAR-y["ph"]+y["ph"]*i,y["ulam"],.24) for i in range(3)])-BR).ravel(); g["latte_ar"]=(pj([(y["r0"]+y["pr"]*i,y["ul"],y["vl"]) for i in range(6)])-RA).ravel(); g["latte_mi"]=(pj([(y["m0"]+y["pm"]*i,y["ul"],y["vl"]) for i in range(6)])-MI).ravel()
    g["lame_mi"]=(pj([(CMI-y["ph"]+y["ph"]*i,y["ulam"],.24) for i in range(2)])-BM).ravel(); g["latte_av"]=(pj([(y["av0"]+y["pav"]*i,y["ul"],y["vl"]) for i in range(8)])-AV).ravel()
    A=np.linspace(-87.2,-47,90); g["bord"]=dist(BORD,pj(np.c_[A,uf(A),pl(A,.12)])); B=np.linspace(y["ac"],-47,60)
    g["arete"]=dist(ARETE,pj(np.c_[B,uf(B)-y["xe"],B*0+y["vp"]])); g["pied"]=dist(PIED[1:],pj(np.c_[B,uf(B)-y["xf"],B*0+y["vf"]])); g["haut"]=dist(HAUT,pj(np.c_[B,B*0+y["uh"],B*0+y["vp"]])); U=np.linspace(1.4,5.6,40); g["cassure"]=dist(PLIS,pj(np.c_[U*0+y["ac"],U,U*0+y["vp"]])); B9=np.linspace(-82,-47,60); g["bas_latte"]=dist(DESSOUS,pj(np.c_[B9,B9*0+.90,B9*0+.19]))*.5
    bas=np.array([y["dl"],np.sin(y["th"]),-np.cos(y["th"])]); g["horizon"]=np.array([(Rc(cam).T@np.r_[(np.array(p)-cam[8:10])/cam[6],1.0])@bas/np.linalg.norm(np.r_[(np.array(p)-cam[8:10])/cam[6],1.0])*cam[6]/4 for p in HOR])
    P=dict(ul=(.50,.05),vl=(.25,.05),ulam=(.66,.05),ph=(1.14,.05),tf=(.2254,.03),th=(np.radians(82),.05),dl=(0,.03),vf=(.14,.05),axe=(-85.6,.3)); 
    if pr: P.update(vp=(.72,.10),uh=(1.75,.25))
    g["reg"]=np.array([(y[k]-m)/s for k,(m,s) in P.items()]+[cam[7]/.05]); g["pp"]=(cam[8:10]-np.array([640.,360.]))/500.
    return g if detail else np.concatenate(list(g.values()))/2.0
def inv2(x,p,v,plie=0,x0=(-80,3.),tf=None):
    y=dict(zip(NOMS2,x[N:])); f=lambda z: proj(x[:N],np.array([[z[0],z[1],v-(y["tf"]*max(0,PLI-z[0]) if plie else 0)]]))[0]-np.array(p,float); s=least_squares(f,x0,x_scale=[2,1]); return s.x if np.abs(s.fun).max()<.5 else np.array([np.nan]*2)
if __name__=="__main__":
    rng=np.random.default_rng(3); S0=[np.array(s) for s in json.load(open("cam900g.json"))["1"]]; best=[]; t0=time.time()
    for i in range(60):
        c=S0[i%len(S0)][:N].copy(); c+=rng.normal(size=10)*np.array([8,2,4,.35,.25,.2,150,0,90,90])*(i>0); c[6]=abs(c[6])+rng.uniform(0,500)
        x0=np.r_[c,.5,.25,-81.9,1.5,-73,1.3,-62.5,1.2,1.14,-85.6,.225,1.43,0,.72,1.6,.8,.14,1.75,-77,.66]
        try: q=least_squares(res2,np.clip(x0,LO2+1e-6,HI2-1e-6),bounds=(LO2,HI2),x_scale=XS2,loss="soft_l1",max_nfev=300)
        except Exception as e: continue
        best.append((q.cost,q.x))
        if time.time()-t0>420: break
    best.sort(key=lambda t:t[0]); print("couts",np.round([b[0] for b in best[:12]],1),len(best)); vu=[]
    for c,x in best:
        if any(np.abs(x[:3]-z[:3]).max()<2 for z in vu): continue
        vu.append(x); 
        if len(vu)>3: break
        print("\ncout %.1f camera a %.1f u %.1f v %.1f lacet %.2f tangage %.2f roulis %.2f f %.0f k1 %.3f c %.0f %.0f"%(c,*x[:10])); print("  "," ".join("%s=%.2f"%k for k in zip(NOMS2,x[N:]))); print("   "," ; ".join("%s %s"%(k,np.round(v,1)) for k,v in res2(x,True).items()))
    json.dump([list(map(float,z)) for z in vu],open("cam900h.json","w"))
