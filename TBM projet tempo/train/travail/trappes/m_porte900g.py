# -*- coding: utf-8 -*-
"""Centre optique libre, axe de charniere non impose ; (i) section libre, (ii) section tiree vers celle du 960."""
from m_porte900e import *
import time
S0=[np.array(s) for s in json.load(open("cam900f.json"))][:3]; LO[6]=120; HI[N+NOMS.index("vp")]=2.2
PR=dict(vp=(.72,.08),xe=(1.72,.2),xf=(.93,.12),vf=(.14,.04),uh=(1.72,.15))
def resv(x,pr):
    g=res(x,True); g["pp"]=(x[8:10]-np.array([640.,360.]))/500.; g["horizon"]=g["horizon"]*3; g["axe"]=g["axe"]*np.array([1,.05]); y=dict(zip(NOMS,x[N:]))
    if pr: g["960"]=np.array([(y[k]-m)/s*2 for k,(m,s) in PR.items()])
    return np.concatenate(list(g.values()))/2.0
rng=np.random.default_rng(8); R={}
for pr in (0,1):
    S=[]; t0=time.time()
    for i in range(24):
        x0=S0[i%len(S0)].copy(); x0[:10]+=rng.normal(size=10)*np.array([3,1,2,.15,.15,.1,120,0,80,80]); x0[6]=abs(x0[6])+rng.uniform(0,400)
        if pr:
            for k,(m,s) in PR.items(): x0[N+NOMS.index(k)]=m
        q=least_squares(lambda x:resv(x,pr),np.clip(x0,LO+1e-6,HI-1e-6),bounds=(LO,HI),x_scale=XS,loss="soft_l1",max_nfev=260); S.append((q.cost,q.x))
        if time.time()-t0>270: break
    S.sort(key=lambda t:t[0]); print("\nsection tiree vers le 960" if pr else "\nsection libre","couts",np.round([s[0] for s in S[:10]],1),len(S)); vu=[]
    for c,x in S:
        if any(np.abs(x[:7]-y[:7]).max()<2 for y in vu): continue
        vu.append(x)
        if len(vu)>2: break
        print(" cout %.1f camera a %.1f u %.1f v %.1f lacet %.2f tangage %.2f roulis %.2f f %.0f k1 %.3f c %.0f %.0f"%(c,*x[:10]),"|"," ".join("%s=%.2f"%k for k in zip(NOMS,x[N:])),"| ouv %.0f pli %.1f"%(np.degrees(x[N+13]),np.degrees(np.arctan(x[N+12]))))
        print("   "," ; ".join("%s %s"%(k,np.round(v,1)) for k,v in res(x,True).items()))
    R[pr]=[list(map(float,s)) for s in vu]
json.dump(R,open("cam900g.json","w"))
