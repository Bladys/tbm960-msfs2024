import numpy as np
z=np.load("refonte/retours_copie6/console/env.npz",allow_pickle=True); Q,K,N=z["Q"],z["K"],z["N"]
def coupe(sel,n0):
    # intersection plan n=n0 : segments (u,v)
    T=Q[np.isin(K,sel)]; S=[]
    for a,b in ((0,1),(1,2),(2,0)):
        d=T[:,b,2]-T[:,a,2]; t=np.where(abs(d)>1e-9,(n0-T[:,a,2])/np.where(abs(d)>1e-9,d,1),-1); ok=(t>=0)&(t<=1); p=T[:,a]+t[:,None]*(T[:,b]-T[:,a]); S.append((ok,p))
    out=[]
    for i in range(len(T)):
        P=[p[i,:2] for ok,p in S if ok[i]]
        if len(P)>=2: out.append((P[0],P[1]))
    return np.array(out) if out else np.zeros((0,2,2))
co=[i for i,n in enumerate(N) if "COQUE" in n]; pl=[i for i,n in enumerate(N) if "PLANCHE_CENTRE" in n]; vi=[i for i,n in enumerate(N) if "VITRE_PB" in n]; tl=[i for i,n in enumerate(N) if "TAB_LOG" in n]
for nom,s in (("coque",co),("vitre",vi),("planche",pl)):
    print(nom)
    for n0 in (-5,-15,-28,-40,-60,-80,-100,-120,-150,-180,-220):
        S=coupe(s,n0); r=[]
        for u in (170,200,240,280,300,320,340,360,375,385):
            v=[]
            for a,b in S:
                if (a[0]-u)*(b[0]-u)<=0 and abs(b[0]-a[0])>1e-6: v.append(a[1]+(u-a[0])/(b[0]-a[0])*(b[1]-a[1]))
            v=sorted(v); r.append("/".join("%.0f"%x for x in v if -40<x<70) or "-")
        print("n %5d "%n0+"  ".join("%14s"%x for x in r))
t=np.load("cockpit_d/zones/planche_centre/travail/tablette.npz")
for j in (0,2,4,6,8,10,12,20): V=t["corps_%02d_v"%j]; print(j,round(float(t["temps"][j]),2),V.min(0).round(1),V.max(0).round(1))
L=t["TAB_LOGEMENT_0_v"][t["TAB_LOGEMENT_0_t"]]; nn=np.cross(L[:,1]-L[:,0],L[:,2]-L[:,0]); 
for i in range(0,len(L),6): print(L[i].round(1).tolist(),(nn[i]/np.linalg.norm(nn[i])).round(2))
